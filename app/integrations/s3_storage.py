from functools import lru_cache
from typing import BinaryIO

import boto3
from botocore.client import Config
from botocore.exceptions import ClientError
from starlette.concurrency import run_in_threadpool

from app.config import settings


class S3Storage:
    """Adapter around an S3-compatible storage (AWS S3 / MinIO).

    boto3 is synchronous, so its blocking calls are offloaded to a threadpool
    to keep the async event loop responsive.
    """

    def __init__(
        self,
        endpoint_url: str,
        access_key: str,
        secret_key: str,
        bucket: str,
        region: str,
    ) -> None:
        self.bucket = bucket
        self.client = boto3.client(
            "s3",
            endpoint_url=endpoint_url,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=region,
            config=Config(
                signature_version="s3v4",
                s3={"addressing_style": "path"},
            ),
        )

    async def ensure_bucket(self) -> None:
        try:
            await run_in_threadpool(self.client.head_bucket, Bucket=self.bucket)
        except ClientError:
            await run_in_threadpool(self.client.create_bucket, Bucket=self.bucket)

    async def upload_fileobj(self, fileobj: BinaryIO, key: str, content_type: str | None = None) -> str:
        extra_args = {"ContentType": content_type} if content_type else {}
        await run_in_threadpool(
            self.client.upload_fileobj, fileobj, self.bucket, key, ExtraArgs=extra_args
        )
        return key

    async def delete(self, key: str) -> None:
        await run_in_threadpool(self.client.delete_object, Bucket=self.bucket, Key=key)

    async def presigned_url(self, key: str, expires_in: int | None = None) -> str:
        expires = expires_in or settings.S3_PRESIGNED_URL_EXPIRE_SECONDS
        return await run_in_threadpool(
            self.client.generate_presigned_url,
            "get_object",
            Params={"Bucket": self.bucket, "Key": key},
            ExpiresIn=expires,
        )


@lru_cache
def get_s3_storage() -> S3Storage:
    return S3Storage(
        endpoint_url=settings.S3_ENDPOINT_URL,
        access_key=settings.S3_ACCESS_KEY,
        secret_key=settings.S3_SECRET_KEY,
        bucket=settings.S3_BUCKET,
        region=settings.S3_REGION,
    )

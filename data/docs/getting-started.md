# Getting started with Harbor

Harbor is a simple file-storage API. You upload files over HTTPS and get back a stable URL you can share or embed.

## Create your first bucket

A bucket is a container for files. Create one with a POST request:

```
POST /v1/buckets
{ "name": "my-bucket", "region": "us-east" }
```

Bucket names must be globally unique and lowercase. Regions available today are `us-east`, `eu-west`, and `sa-east`.

## Upload a file

Send the file as multipart form data to the bucket:

```
POST /v1/buckets/my-bucket/objects
form field "file": <binary>
```

The response includes the object `id`, its public `url`, and the `size` in bytes. Files up to 5 GB are supported on a single upload; larger files must use the multipart upload flow.

## Download a file

Every uploaded object gets a permanent URL of the form `https://cdn.harbor.dev/<bucket>/<object-id>`. Objects in private buckets require a signed URL, which you generate with `POST /v1/buckets/my-bucket/objects/<id>/sign`.

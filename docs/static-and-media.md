# Static and media files

`STORAGE_BACKEND` chooses where static and uploaded files are kept: `local` (the default), `s3` or `gcs`. Any other value stops Django from starting.

## Local files

Put your CSS, JavaScript and images in an app's `static/` folder, such as `apps/misc/static/css/site.css`, or in the top-level `static/` for files that belong to no app. Use them with `{% static 'css/site.css' %}`.

`make static` **collects** all of them into `staticfiles/`, which Git ignores. Don't keep source files there.

[WhiteNoise](https://whitenoise.readthedocs.io) serves static files, so no other web server is needed for them:

- With `DEBUG=on`, straight from the source folders.
- With `DEBUG=off`, from `staticfiles/`, so collect them first. The production Docker image does it when it is built.

In the `development` and `production` settings, collected files are compressed and get a hash in their name, so browsers can keep them. A page that names a file that was not collected, including `BRAND_LOGO` or `BRAND_FAVICON`, fails with an error. So does `collectstatic`, if a CSS file refers to a missing file.

Uploads go to `media/`. Django serves them only with `DEBUG=on`, and WhiteNoise does not: see [Deployment](deployment.md).

## Buckets

With `s3` or `gcs`, static files and uploads go to **two different buckets**, and Django does not start with only one:

| | Static files | Uploads |
| --- | --- | --- |
| Bucket access | Public read | Private |
| Links | Plain, so browsers can cache them | Signed, and they expire |

Never make the upload bucket public. An upload with the name of an existing file is renamed, not overwritten.

Browsers only load fonts and JavaScript modules from another domain if it allows it. If your static files include any, add a CORS rule for your site to the static bucket.

## Amazon S3

1. Create the upload bucket, leaving **Block all public access** on.
2. Create the static bucket, turn that setting off and add this bucket policy:

   ```json
   {
     "Version": "2012-10-17",
     "Statement": [{
       "Effect": "Allow",
       "Principal": "*",
       "Action": "s3:GetObject",
       "Resource": "arn:aws:s3:::your-static-bucket/*"
     }]
   }
   ```

3. Create a user or role that can use both: `s3:ListBucket` on the buckets, and `s3:GetObject`, `s3:PutObject`, `s3:DeleteObject` on their objects.
4. Set the variables:

   ```text
   STORAGE_BACKEND=s3
   AWS_STORAGE_BUCKET_NAME=your-upload-bucket
   AWS_STATIC_BUCKET_NAME=your-static-bucket
   AWS_S3_REGION_NAME=us-east-1
   AWS_ACCESS_KEY_ID=...
   AWS_SECRET_ACCESS_KEY=...
   ```

   On AWS, give the server a role instead, and leave out the two keys. To serve static files through a CDN or another domain, set `AWS_STATIC_CUSTOM_DOMAIN`. For a service compatible with S3, such as MinIO or Cloudflare R2, also set `AWS_S3_ENDPOINT_URL`; R2 also needs `AWS_STATIC_CUSTOM_DOMAIN`, as its endpoint is never public.

5. Run `make static` to upload the static files, on each deploy that changes them. The production image has no `make`: see [Deployment](deployment.md).

Links to uploads expire after an hour.

## Google Cloud Storage

1. Create two buckets with uniform bucket-level access. On the static bucket, give `allUsers` the role **Storage Object Viewer**. Leave the upload bucket private.
2. Give a service account the role **Storage Object Admin** on both, and give the app its [credentials](#google-credentials).
3. Set the variables:

   ```text
   STORAGE_BACKEND=gcs
   GS_BUCKET_NAME=your-upload-bucket
   GS_STATIC_BUCKET_NAME=your-static-bucket
   ```

4. Run `make static` to upload the static files, on each deploy that changes them. The production image has no `make`: see [Deployment](deployment.md).

Links to uploads expire after a day.

### Google credentials

**On Google Cloud** (Cloud Run, Compute Engine, GKE and others), run the app as the service account and use no key file. Such an identity has no private key to sign the links to uploads with, so also:

1. Set `GS_IAM_SIGN_BLOB=on`.
2. Enable the IAM Service Account Credentials API.
3. Give the service account the role **Service Account Token Creator** on itself.

**Elsewhere**, create a key for the service account and set the path of its file:

```text
GOOGLE_APPLICATION_CREDENTIALS=gcpCredential.json
```

A relative path starts at the folder the app runs from, the project root. In Docker production the image does not contain the file, so mount it into the containers and give the path inside them.

Never commit the key file. Git and the Docker build both ignore `gcpCredential.json`; if you use another file name, add it to `.gitignore` and `.dockerignore`.

A `gcpCredential.json` file is only read when `GOOGLE_APPLICATION_CREDENTIALS` names it.

`STORAGE_BACKEND` replaces `USE_STORAGE`. A project that still has `USE_STORAGE=on` does not start until it is changed.

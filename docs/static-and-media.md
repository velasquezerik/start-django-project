# Static and media files

## Local files

Put your CSS, JavaScript and images in an app's `static/` folder, such as `apps/misc/static/css/site.css`, and use them with `{% static 'css/site.css' %}`.

The top-level `static/` folder is where `make static` **collects** files. Git ignores its contents, so don't keep source files there.

Uploads go to `media/`.

With `DEBUG=on`, Django serves both. With `DEBUG=off` it serves neither: see [Deployment](deployment.md).

## Google Cloud Storage

Both static and uploaded files can be stored in a bucket:

1. Put a service account key in `gcpCredential.json` at the project root.
2. Set the variables:

   ```text
   USE_STORAGE=on
   GS_BUCKET_NAME=your-bucket
   ```

3. Run `make static` to upload the static files.

Never commit the key file. Git and the Docker build both ignore `gcpCredential.json`; if you use another file name, add it to `.gitignore` and `.dockerignore`.

Amazon S3 is not set up yet.

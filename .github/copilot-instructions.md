# Workflow

The environment variable `DEPS_IMAGE` contains the Docker image with all dependencies pre-installed.
**All project code and tests MUST run inside this container:**

```bash
docker run --rm -v "$(pwd):/repo" -w /repo "$DEPS_IMAGE" python3 -m pytest simplejson/tests/test_errors.py::TestErrors::test_decode_error simplejson/tests/test_errors.py::TestErrors::test_scan_error simplejson/tests/test_fail.py::TestFail::test_array_decoder_issue46 -xvs
```

Do NOT `pip install` on the host — the container already has everything.
Make sure all tests passed after making changes.

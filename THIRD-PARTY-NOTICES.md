# Third-party notices

The initial source tree and distributions contain no third-party source code,
tests, documentation, model weights, or assets. Spark and Hugging Face
dependencies are optional and installed separately; their packages retain
their own upstream license terms.

The PySparky reusable workflow at commit
`b4ae890bded57793705ad7f1e514a6e8741912f3` invokes:

- `actions/checkout` at `3d3c42e5aac5ba805825da76410c181273ba90b1`.
- `jdx/mise-action` at `3277a0f272901982804abc53abd93520db809be4`.

These actions execute in GitHub Actions and are not copied into this
repository; their source and license terms remain with their upstream
projects.

Before copying, adapting, or bundling third-party material, record its exact
source and license here, preserve applicable notices, and include required
license text in affected distributions.

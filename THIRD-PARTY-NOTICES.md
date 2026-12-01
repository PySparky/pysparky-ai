# Third-party notices

The source tree and distributions contain no third-party source code, tests,
documentation, model weights, or assets. Optional runtime dependencies are
installed as separate distributions and retain their upstream license terms:

- PySpark 3.5.8 (`spark` extra): Apache-2.0; see the
  [Spark license](https://github.com/apache/spark/blob/master/LICENSE).
- Transformers (`huggingface` extra): Apache-2.0; see the
  [Transformers license](https://github.com/huggingface/transformers/blob/main/LICENSE).
- PyTorch (`huggingface` extra): BSD 3-Clause terms; see the
  [PyTorch license](https://github.com/pytorch/pytorch/blob/main/LICENSE).

`uv.lock` records the versions resolved for development and CI. No dependency
source is copied into this repository. Recheck upstream terms when changing
dependencies or bundling third-party material.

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

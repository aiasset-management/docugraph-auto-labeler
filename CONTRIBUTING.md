# Contributing

Thanks for helping improve DocuGraph Auto Labeler. This repository holds a demo, a
sample dataset and examples. The labelling model and the web application are a hosted
product and are not part of it.

## Ways to help

- **Request an export format.** Tell us which format you need and what will read it:
  [open a format request](https://github.com/aiasset-management/docugraph-auto-labeler/issues/new?template=format_request.yml).
- **Report a labelling problem.** If a box or label in `samples/` or in your own export
  looks wrong, open an issue with the file name, the page and the annotation id.
- **Improve the examples.** New notebooks and fixes to the existing ones are welcome.
- **Ask a question** in [Discussions](https://github.com/aiasset-management/docugraph-auto-labeler/discussions).

Please do not edit the labels in `samples/`. They are the model's output as exported,
and the sample is meant to show it as it is.

## Before you open a pull request

The CI check validates the sample data, the links in every Markdown file, the README
example and the notebooks. Run it locally first:

```bash
pip install pillow matplotlib nbformat nbclient ipykernel ruff==0.17.7
ruff check .
python .github/scripts/check_repo.py
```

Keep pull requests small and focused, and write the description for someone who has
not read the issue.

## Code of conduct

By participating you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).

## Licence

Contributions are accepted under the Apache License 2.0, the licence of this
repository. You keep the copyright in your contribution.

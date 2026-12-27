# M02 | Verified CPU environment

Standard CPython 3.14.6 on Windows AMD64, isolated in the ignored repository-root .venv-ml with system site packages disabled. Bundled pip 26.1.2 was retained. The [version pins](../../machine_learning/requirements-ml.txt) describe the approved set. Use the [platform lock](../../machine_learning/requirements-ml-cp314-win_amd64.lock) for installation. It binds one authorized wheel digest per version.

## Verified artifacts

Each release link points to the official PyPI JSON metadata. SHA-256 matched the published digest for each downloaded file before installation and cleanup. The first four use the standard CPython ABI. The remaining wheels support Python 3 across platforms.

| File and metadata | SHA-256 |
| --- | --- |
| [pandas-3.0.3-cp314-cp314-win_amd64.whl](https://pypi.org/pypi/pandas/3.0.3/json) | `3c20a521bbb85902f79f7270c80a59e1b5452d96d170c034f207181870f97ac5` |
| [numpy-2.4.6-cp314-cp314-win_amd64.whl](https://pypi.org/pypi/numpy/2.4.6/json) | `b507f5c4c1d508876d1819b6bf9a49d365b96320b5d4993426b33a23ca4b8261` |
| [scikit_learn-1.8.0-cp314-cp314-win_amd64.whl](https://pypi.org/pypi/scikit-learn/1.8.0/json) | `56079a99c20d230e873ea40753102102734c5953366972a71d5cb39a32bc40c6` |
| [scipy-1.17.1-cp314-cp314-win_amd64.whl](https://pypi.org/pypi/scipy/1.17.1/json) | `3877ac408e14da24a6196de0ddcace62092bfc12a83823e92e49e40747e52c19` |
| [joblib-1.5.3-py3-none-any.whl](https://pypi.org/pypi/joblib/1.5.3/json) | `5fc3c5039fc5ca8c0276333a188bbd59d6b7ab37fe6632daa76bc7f9ec18e713` |
| [threadpoolctl-3.6.0-py3-none-any.whl](https://pypi.org/pypi/threadpoolctl/3.6.0/json) | `43a0b8fd5a2928500110039e43a5eed8480b918967083ea48dc3ab9f13c4a7fb` |
| [python_dateutil-2.9.0.post0-py2.py3-none-any.whl](https://pypi.org/pypi/python-dateutil/2.9.0.post0/json) | `a8b2bc7bffae282281c8140a97d3aa9c14da0b136dfe83f850eea9a5f7470427` |
| [six-1.17.0-py2.py3-none-any.whl](https://pypi.org/pypi/six/1.17.0/json) | `4721f391ed90541fddacab5acf947aa0d3dc7d27b2e1e8eda2be8970586c3274` |
| [tzdata-2026.2-py2.py3-none-any.whl](https://pypi.org/pypi/tzdata/2026.2/json) | `bbe9af844f658da81a5f95019480da3a89415801f6cc966806612cc7169bffe7` |

## Reproduction on an authorized clean workstation

Check the interpreter build, space, [budget](environment-plan.md) and Git exclusion first. Never overwrite an existing environment. Create a fresh isolated environment only when needed. In a new off-repository temporary directory obtain exactly the files above using their official files.pythonhosted.org URLs from PyPI. Compare sizes and SHA-256 with metadata and the lock, reject extra files, then set $stage to that directory. From the repository root use PowerShell in a clean session.

```powershell
$py = '.\.venv-ml\Scripts\python.exe'
$env:PIP_CONFIG_FILE = 'NUL'
$lock = 'machine_learning/requirements-ml-cp314-win_amd64.lock'
& $py -I -B -m pip --isolated --disable-pip-version-check --no-cache-dir install --no-compile --no-index --find-links $stage --only-binary=:all: --require-hashes -r $lock --dry-run
```

Proceed only if the resolver selects exactly the nine pins in a fresh environment. Repeat the same installation command without --dry-run. Verify using the following commands, stopping on any failure.

```powershell
& $py -I -B -m pip --isolated --disable-pip-version-check --no-cache-dir check
& $py -B -m unittest discover -s tests -p test_ml_environment.py -v
& $py -B -m unittest discover -s tests -p test_data_audit.py -v
```

Verify the four original digests against the acquisition manifests again. Remove only the verified temporary downloads from this run after success. The [synthetic suite](../../tests/test_ml_environment.py) checks isolation, versions, module locations and small in-memory operations. It expects only bundled pip plus the nine approved distributions. No activation or global installation is needed.

# M7.4 Production PWA Endpoint Identity Hotfix

This is an overlay patch, not a complete repository and not a deployment. Apply it to the root of the `apotek-smart-pos` production repository.

## Files
- `pwa-config.js`: production root Pages configuration.
- `deploy-assets/pwa/pwa-config.js`: production package source configuration.
- `tools/predeploy.py`: adds exact staging endpoint matching when `--probe` is used and checks root/source config consistency.
- `tools/validate-production-pwa.py`: verifies production endpoint identity in root, source, packaged output, and PWA ZIP.

## Apply
Copy the files in this overlay to the same relative paths in the repository, replacing existing files when prompted. Preserve `shellVersion`, API protocol, auth settings, and `api-bridge.js`.

## Validate in Windows CMD
```cmd
python -m py_compile tools\predeploy.py tools\validate-production-pwa.py
python tools\package-deployments.py --strict
python tools\validate-production-pwa.py
findstr /S /I /N "https://script.google.com/macros/s/AKfycbxhtRJl_oxPdQDS5adWc7b6sANfeDkEcdhuqfkaZb85gSPPcoPyVKRmD9fyinjLkunw1Q/exec" pwa-config.js deploy-assets\pwa\pwa-config.js dist\deploy\pwa\pwa-config.js
```
The final `findstr` command should report `INFO: Could not find files for the given pattern(s).` or no matches.

For staging repository validation, `python tools\predeploy.py --probe --gas-url "<STAGING_GAS_URL>" --pwa-url "<STAGING_PWA_URL>"` now requires the PWA config to match the explicitly supplied staging GAS URL exactly. Run this against the staging checkout/config, not the production checkout.

## Important release controls
- Do not push or deploy as part of applying this patch.
- Re-run M7 release preparation and authorization after packaging because hashes and release evidence change.
- Do not edit or remove `dist/deploy/.preserved-unowned/`.
- This patch does not itself prove production GAS version 435 or perform live deployment.

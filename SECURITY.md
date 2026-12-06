# Security

This skill runs a local CLI (`agy`) with the permissions you give it, so a bug here could let agy read or write more than intended.

## Reporting a problem

Please **do not open a public issue** for a security problem. Report it privately through GitHub instead: the **Security** tab, then **Report a vulnerability**.

Include what you ran, what happened, and what you expected. You will get a reply as soon as the maintainer can look at it.

## In scope

- The runner allowing writes or reads it shouldn't (for example, writing without `-w`).
- The runner hiding a denied or failed agy run as a success.
- Anything that could leak prompts, files or tokens.

Problems in agy itself belong with its vendor.

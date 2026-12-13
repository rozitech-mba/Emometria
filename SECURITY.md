# Security

Emometria is a research platform that accompanies an MBA dissertation and two preregistered studies. It is not a production SaaS and does not have a hardened security boundary. The notes below cover the practical concerns for running and sharing it safely.

## API keys and secrets

- **Never commit API keys** or other credentials to the repository.
- Provide keys through a local `.env` file (see [.env.example](.env.example)) or environment variables. The `.env` file is excluded by [.gitignore](.gitignore) and must stay out of version control.
- The desktop application keeps its keys in its own Qt `QSettings` store ("Emometria"/"Emometria 1.1"), in the operating system's standard settings location **outside this repository**. On its first start it imports from the 1.0.0 store only the two API keys and a few settings, and it never writes to the 1.0.0 store. Keys entered in the application are never written into the project tree.
- The Study 1 command-line runner (`run_experiment.py`) reads keys from `ANTHROPIC_API_KEY` / `OPENROUTER_API_KEY`, or from a `--api-key` argument. Avoid passing keys on the command line on shared machines, where they may be visible in shell history or the process list.
- The Study 2 runner (`run_study2.py`) reads keys only from `.env` and never takes a key as an argument; its records store each request body redacted, without headers.
- If a key is ever exposed, revoke and rotate it with the relevant provider immediately.

## Reporting a security issue

If you find a security issue (for example, a way the platform could leak a credential), please report it **privately to the maintainer** rather than opening a public issue. Contact details are available via the repository at https://github.com/rozitech-mba/Emometria.

## Scope

This platform makes outbound calls to model-provider APIs using credentials you supply. It does not run a server, accept inbound network connections, or process untrusted input from third parties. Treat it as research tooling for your own use, not as a multi-tenant service.

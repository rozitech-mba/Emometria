# Security

Emometria is a research platform that accompanies an MBA dissertation. It is not a production SaaS and does not have a hardened security boundary. The notes below cover the practical concerns for running and sharing it safely.

## API keys and secrets

- **Never commit API keys** or other credentials to the repository.
- Provide keys through environment variables or a local `.env` file (see [.env.example](.env.example)). The `.env` file is excluded by [.gitignore](.gitignore) and must stay out of version control.
- The desktop GUI stores keys via Qt `QSettings`, in the operating system's standard settings location **outside this repository**. Keys entered in the GUI are never written into the project tree.
- The CLI runner reads keys from `ANTHROPIC_API_KEY` / `OPENROUTER_API_KEY`, or from a `--api-key` argument. Avoid passing keys on the command line on shared machines, where they may be visible in shell history or the process list.
- If a key is ever exposed, revoke and rotate it with the relevant provider immediately.

## Reporting a security issue

If you find a security issue (for example, a way the platform could leak a credential), please report it **privately to the maintainer** rather than opening a public issue. Contact details are available via the repository at https://github.com/rozitech-mba/emometria.

## Scope

This platform makes outbound calls to model-provider APIs using credentials you supply. It does not run a server, accept inbound network connections, or process untrusted input from third parties. Treat it as research tooling for your own use, not as a multi-tenant service.

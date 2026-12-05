# Kubernetes Homelab

GitOps-managed Kubernetes homelab (`staging`) powered by **FluxCD** and **Kustomize**, featuring **SOPS**-encrypted secrets, automated dependency updates via an in-cluster **Renovate** `CronJob`, observability via **kube-prometheus-stack**, a **Homepage** dashboard (`http://homepage.homelab.local`), local HTTP ingress via **Traefik** (`*.homelab.local`), and self-hosted **Audiobookshelf** and **Linkding** workloads.

---

## Architecture Overview

### 1. Network & Dashboard Traffic

```mermaid
flowchart LR
    subgraph Client["Browser (/etc/hosts)"]
        FF["Firefox\n192.168.0.190"]
    end

    subgraph Edge["Ingress & Tunnels"]
        Traefik["Traefik (:80)\n*.homelab.local"]
        CF["Cloudflare Tunnels\nExternal Access"]
    end

    subgraph Workloads["Cluster Services"]
        HP["Homepage\nservices.yaml + bookmarks.yaml"]
        Grafana["Grafana + Prometheus\nmonitoring"]
        ABS["Audiobookshelf\naudiobookshelf"]
        LD["Linkding\nlinkding"]
    end

    FF -->|"[http://homepage.homelab.local](http://homepage.homelab.local)\n[http://grafana.homelab.local](http://grafana.homelab.local)"| Traefik
    Traefik --> HP
    Traefik --> Grafana

    FF -->|"External tunnel URLs"| CF
    CF --> ABS
    CF --> LD

    HP -.->|"widget + siteMonitor\n.svc.cluster.local"| Grafana
    HP -.->|"siteMonitor\n.svc.cluster.local"| ABS
    HP -.->|"siteMonitor\n.svc.cluster.local"| LD
```

### 2. GitOps, SOPS & Renovate

```mermaid
flowchart LR
    subgraph Git["GitHub Repository (main)"]
        Sops[".sops.yaml\nEncrypted Secrets"]
        Clusters["clusters/staging/\nflux-system, infrastructure,\nmonitoring, apps"]
        InfraSrc["infrastructure/controllers/\nRenovate CronJob"]
        MonSrc["monitoring/\nkube-prometheus-stack\nand grafana-local Ingress"]
        AppSrc["apps/\nhomepage, audiobookshelf,\nlinkding"]
    end

    subgraph Control["Cluster GitOps & Automation"]
        Flux["FluxCD\nSource + Kustomize Controllers"]
        SopsDec["SOPS Decryption\nAt Reconciliation"]
        Renovate["Renovate CronJob\nDependency Checks"]
    end

    subgraph Targets["Reconciled Cluster State"]
        MonLive["Monitoring and Ingress\nTraefik + Grafana"]
        AppLive["App Workloads\nHomepage, ABS, Linkding"]
    end

    Clusters --> Flux
    Flux -->|"Reconciles"| InfraSrc
    Flux -->|"Reconciles"| MonSrc
    Flux -->|"Reconciles"| AppSrc

    Sops -.->|"Decrypts secrets"| SopsDec
    SopsDec --> MonLive
    SopsDec --> AppLive

    MonSrc --> MonLive
    AppSrc --> AppLive

    InfraSrc --> Renovate
    Renovate -.->|"Opens update PRs"| Git
```

---

## Local Routing & Service Access

- **Local HTTP Ingress (`*.homelab.local`):** Routes over plain HTTP (`web` entrypoint on Traefik LoadBalancer IP `192.168.0.190:80`) for `http://homepage.homelab.local` and `http://grafana.homelab.local`, avoiding `.dev` HSTS enforcement and self-signed TLS prompts.
- **Cloudflare Tunnels:** **Audiobookshelf** and **Linkding** remain exposed externally through Cloudflare Tunnels while using cluster-internal `*.svc.cluster.local` endpoints for Homepage monitoring and API widgets.
- **Local DNS (`/etc/hosts`):** Map `192.168.0.190` to your local `.homelab.local` hostnames and flush the macOS DNS cache after edits:

```text
192.168.0.190 homepage.homelab.local grafana.homelab.local
```

```bash
dscacheutil -flushcache; sudo killall -HUP mDNSResponder 2>/dev/null || true
```

---

## Homepage Dashboard & Browser Setup

- **`services.yaml` (`apps/base/homepage/configmap.yaml`):** Configures **Grafana** (`http://grafana.homelab.local`) and **Audiobookshelf** live API widgets alongside `siteMonitor` checks over cluster-internal service addresses (`*.svc.cluster.local`), while **Linkding** uses `siteMonitor` and links to its Cloudflare Tunnel URL.
- **`bookmarks.yaml` (`apps/base/homepage/configmap.yaml`):** Organizes categories (such as **Daily Tabs** and **GitHub**) with 2-space YAML indentation and direct icon URLs or `abbr` fallbacks when a bare `.png` lookup does not resolve.
- **Firefox Startup Page:** Set **Homepage and new windows** to **Custom URLs…** → `http://homepage.homelab.local` under Firefox **Settings → Home** (optionally paired with a new-tab extension such as *New Tab Override* for `Cmd+T`).

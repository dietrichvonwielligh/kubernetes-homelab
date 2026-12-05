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

    HP -.->|"widget + siteMonitor\n(.svc.cluster.local)"| Grafana
    HP -.->|"siteMonitor\n(.svc.cluster.local)"| ABS
    HP -.->|"siteMonitor\n(.svc.cluster.local)"| LD

**### 2. GitOps, SOPS & Renovate**

flowchart LR
    subgraph Git["GitHub Repository (main)"]
        Sops[".sops.yaml\nEncrypted Secrets"]
        Clusters["clusters/staging/\nflux-system, infrastructure,\nmonitoring, apps"]
        InfraSrc["infrastructure/controllers/\nRenovate CronJob"]
        MonSrc["monitoring/\nkube-prometheus-stack\n& grafana-local Ingress"]
        AppSrc["apps/\nhomepage, audiobookshelf,\nlinkding"]
    end

    subgraph Control["Cluster GitOps & Automation"]
        Flux["FluxCD\nSource + Kustomize Controllers"]
        SopsDec["SOPS Decryption\nAt Reconciliation"]
        Renovate["Renovate CronJob\nDependency Checks"]
    end

    subgraph Targets["Reconciled Cluster State"]
        MonLive["Monitoring & Ingress\n(Traefik + Grafana)"]
        AppLive["App Workloads\n(Homepage, ABS, Linkding)"]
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

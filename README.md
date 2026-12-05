# Kubernetes Homelab

GitOps-managed Kubernetes homelab (`staging`) powered by **FluxCD** and **Kustomize**, featuring **SOPS**-encrypted secrets, automated dependency updates via an in-cluster **Renovate** `CronJob`, observability via **kube-prometheus-stack**, a **Homepage** dashboard (`http://homepage.homelab.local`), local HTTP ingress via **Traefik** (`*.homelab.local`), and self-hosted **Audiobookshelf** and **Linkding** workloads.

---

## Architecture Overview

```mermaid
flowchart LR
    subgraph Edge["1. Client & Edge"]
        direction TB
        FF["Firefox (/etc/hosts)\n192.168.0.190"]
        CF["Cloudflare Tunnels\n(External Access)"]
    end

    subgraph Cluster["2. Kubernetes Cluster (staging)"]
        direction TB
        Traefik["Traefik Ingress (:80)\n*.homelab.local"]
        HP["Homepage\n(services.yaml + bookmarks.yaml)"]
        Grafana["Grafana + Prometheus\n(monitoring)"]
        ABS["Audiobookshelf\n(audiobookshelf)"]
        LD["Linkding\n(linkding)"]
    end

    subgraph GitOps["3. Git & FluxCD"]
        direction TB
        Repo["GitHub: main\n(apps/, monitoring/, infra/)"]
        Flux["FluxCD + SOPS\n(Reconciles & Decrypts)"]
        Renovate["Renovate CronJob\n(Dependency PRs)"]
    end

    FF -->|"http://homepage.homelab.local\nhttp://grafana.homelab.local"| Traefik
    FF -->|"External URLs"| CF
    CF --> ABS
    CF --> LD

    Traefik --> HP
    Traefik --> Grafana

    HP -.->|"widget + siteMonitor\n(.svc.cluster.local)"| Grafana
    HP -.->|"siteMonitor (.svc.cluster.local)"| ABS
    HP -.->|"siteMonitor (.svc.cluster.local)"| LD

    Repo -->|"Syncs manifests"| Flux
    Flux -->|"Applies"| Traefik
    Flux -->|"Applies"| HP
    Flux -->|"Applies"| Grafana
    Flux -->|"Applies"| ABS
    Flux -->|"Applies"| LD
    Renovate -.->|"Opens PRs"| Repo

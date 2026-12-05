# Kubernetes Homelab

GitOps-managed Kubernetes homelab (`staging`) powered by **FluxCD** and **Kustomize**, featuring **SOPS**-encrypted secrets, automated dependency updates via an in-cluster **Renovate** `CronJob`, observability via **kube-prometheus-stack**, a **Homepage** dashboard (`http://homepage.homelab.local`), local HTTP ingress via **Traefik** (`*.homelab.local`), and self-hosted **Audiobookshelf** and **Linkding** workloads.

---

## Architecture Overview

```mermaid
flowchart TB
    subgraph External["Client & External Access"]
        Browser["Firefox / LAN Client\n(/etc/hosts -> 192.168.0.190)"]
        Cloudflare["Cloudflare Tunnels\n(External Access)"]
    end

    subgraph Git["Git Repository (kubernetes-homelab)"]
        Sops[".sops.yaml\n(Encrypted Secrets)"]
        Clusters["clusters/staging/\n(flux-system, infrastructure.yaml,\nmonitoring.yaml, apps.yaml)"]
        Infra["infrastructure/controllers/\n(Renovate CronJob)"]
        Mon["monitoring/configs/staging/\n(kube-prometheus-stack & grafana-local Ingress)"]
        Apps["apps/\n(homepage, audiobookshelf, linkding)"]
    end

    subgraph Cluster["Kubernetes Cluster (staging)"]
        Flux["FluxCD\n(gotk-components & gotk-sync)"]
        RenovateJob["Renovate CronJob"]
        Traefik["Traefik Ingress\n(HTTP web entrypoint :80)"]
        Homepage["Homepage Dashboard\n(services.yaml & bookmarks.yaml)"]
        PromStack["kube-prometheus-stack\n(Prometheus + Grafana)"]
        Audiobookshelf["Audiobookshelf\n(Deployment, Service, PVC)"]
        Linkding["Linkding\n(Deployment, Service, PVC)"]
    end

    Browser -->|HTTP :80 *.homelab.local| Traefik
    Traefik --> Homepage
    Traefik --> PromStack

    Browser -->|External Tunnel| Cloudflare
    Cloudflare --> Audiobookshelf
    Cloudflare --> Linkding

    Homepage -.->|Internal Service APIs & siteMonitor| PromStack
    Homepage -.->|Internal Service Monitor| Audiobookshelf
    Homepage -.->|Internal Service Monitor| Linkding

    Clusters --> Flux
    Flux -->|1. Infrastructure| Infra
    Flux -->|2. Monitoring| Mon
    Flux -->|3. Applications| Apps

    Sops -.->|SOPS Decryption| Mon
    Sops -.->|SOPS Decryption| Apps

    Infra --> RenovateJob
    RenovateJob -.->|Opens Update PRs| Git
    Mon --> PromStack
    Apps --> Homepage
    Apps --> Audiobookshelf
    Apps --> Linkding

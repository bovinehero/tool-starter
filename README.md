# Kali Toolbox Starter

This repository is a **starter / notebook** for building containerised security
tools on top of a Kali Linux Docker image.

The baseline pattern is:

- A **Kali container** that you can SSH into from the host.
- **Ansible** used to configure and run tools inside the container.
- **Python** scripts (optional) for programmatic control over the container
  via SSH or the Docker API.

The example here provides a **basic Kali container with working `nmap` and SSH**.

---

## 1. Prerequisites

On the host machine, you should have:

- Docker (or another OCI-compatible runtime)
- The Docker Compose plugin (or `docker-compose`)
- Ansible (for the example playbooks)
- Python 3 (for the example script)

---

## 2. Layout

```text
.
├── README.md
├── metadata.yml
├── docker-compose.yml
├── docker/
│   └── kali-nmap/
│       ├── Dockerfile
│       └── entrypoint.sh
├── ansible/
│   ├── inventory.ini
│   └── playbooks/
│       ├── ping.yml
│       └── nmap_scan.yml
└── python/
    └── ssh_example.py
```

- `docker/kali-nmap/` – Dockerfile and entrypoint for the Kali container.
- `metadata.yaml` – high-level tool metadata
- `docker-compose.yml` – brings up the Kali container with SSH exposed.
- `ansible/` – example inventory and playbooks for managing the container.
- `python/` – simple example of running a command in the container over SSH.

---

## 3. Building and Running the Kali Container

From the repository root:

```sh
# Build the image and start the container in the background
docker compose up -d --build
```

This will:

- Build an image based on `kalilinux/kali-rolling` with `openssh-server` and `nmap`.
- Start a container named `kali-nmap`.
- Expose SSH on **port 2222** on the host.

To check it's running:

```sh
docker ps
```

You should see a container called `kali-nmap` with port `0.0.0.0:2222->22`.

---

## 4. SSH Access from the Host

The container creates a non-root user called `kali` with a default password
`kali` (for local/lab use only). You can change the password via an
environment variable (see below).

From the host:

```sh
ssh kali@localhost -p 2222
# password: kali
```

Once inside the container, `nmap` should be available:

```sh
kali@kali-nmap:~$ nmap -sV localhost
```

> **Warning:** this setup is for local experimentation only. Do not expose
> this container (with password auth and a weak password) to untrusted
> networks.

To change the default password, you can set the `KALI_PASSWORD` environment
variable in `docker-compose.yml` or on the CLI.

---

## 5. Using Ansible with the Container

The `ansible/inventory.ini` file defines a host called `kali-nmap` that
points at `localhost:2222`.

### 5.1. Test Connectivity

```sh
cd ansible
ansible -i inventory.ini kali -m ping
```

You should see a `SUCCESS` response if SSH and Ansible are working.

### 5.2. Run the Example Nmap Playbook

```sh
cd ansible
ansible-playbook -i inventory.ini playbooks/nmap_scan.yml
```

This runs a basic `nmap` scan against `localhost` inside the Kali container
and prints the results to your terminal.

You can use this pattern as a starting point for more complex tool
orchestration and automation.

---

## 6. Using Python to Control the Container

The `python/ssh_example.py` script shows a minimal way to:

- SSH into the Kali container
- Run an `nmap` command
- Print the output

From the repo root:

```sh
cd python
python3 ssh_example.py
```

You can adapt this script to integrate containerised Kali tooling into
larger Python-based workflows.

---

## 7. Setting Up a Local Container Registry (Notes)

For local development, it's often useful to push your custom Kali images to
a **local container registry** so they can be pulled by other hosts or
environments without using a public registry.

Below is a simple pattern using Docker's official `registry` image.

### 7.1. Start a Local Registry

On your host:

```sh
docker run -d       -p 5000:5000       --restart=always       --name registry       registry:2
```

This starts a registry that listens on `localhost:5000`.

### 7.2. Tag and Push Your Kali Image

After you build the image with:

```sh
docker compose build
```

you should see an image named something like `kali-toolbox-starter-kali-nmap`
(or similar) when you run:

```sh
docker images
```

Tag it for your local registry, for example:

```sh
# Replace IMAGE_NAME with the name from `docker images`
docker tag IMAGE_NAME localhost:5000/kali-nmap:latest

# Push to the local registry
docker push localhost:5000/kali-nmap:latest
```

You can now pull this image from any host that can reach your machine's
port 5000 (and is configured to trust it):

```sh
docker pull localhost:5000/kali-nmap:latest
```

### 7.3. Insecure Registry Considerations

- By default, `localhost:5000` is often treated as an insecure registry,
  which is acceptable for **local-only development**.
- If you run the registry on a different host or want to use a hostname
  instead of `localhost`, you may need to configure Docker or your
  container runtime to trust that registry (for example, by adding an
  `insecure-registries` entry to the Docker daemon config, or using TLS).

For a more production-ready setup, you would:

- Put the registry behind TLS.
- Use authentication.
- Possibly use a proper registry service instead of the bare `registry:2`
  container.

---

## 8. Example Next Steps

- Add more tools to the Kali image (e.g. `sqlmap`, `metasploit-framework`).
- Add more Ansible playbooks to orchestrate workflows.
- Use this repo as a base to prototype new containerised security tooling
  before moving it into more production-oriented infrastructure.

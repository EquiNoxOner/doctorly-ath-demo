# Task 1: Ansible Playbooks

This solution provides Ansible playbooks and roles to deploy a .NET Core application with PostgreSQL database using Docker Composer.

## Overview

The solution includes:
- Ansible playbook - orchestrating the deployment
- Reusable roles - Docker installation and Docker Compose setup
- What am I missing is a inventory.ini file for specifying ansible connections
- Basic installation steps

## What Gets Deployed and Set-up

- The playbook deploys a complete stack with PostgreSQL DB and a .NET Core App Sample
- We have the Docker install engine/cli/libraries/service enablement/etc.
- Latest docker compose binary gets downloaded/installed

## Future Improvements

- Create separate environments (dev/staging/prod)
- Add monitoring and log aggregation
- Implement security features

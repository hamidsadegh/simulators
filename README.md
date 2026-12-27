# Cisco Show Command Simulators

Local SSH simulators for Cisco IOS, IOS-XE, and NX-OS read-only diagnostics.
Supports both SSH exec requests and interactive PTY/shell connections with Cisco prompts.

## Run with Docker

With Docker and Docker Compose installed, build and start all three simulators:

```bash
docker compose up --build -d
```

| Platform | SSH address | Host port |
| --- | --- | --- |
| IOS-XE | `127.0.0.1` | `2222` |
| NX-OS | `127.0.0.1` | `2223` |
| IOS | `127.0.0.1` | `2224` |

Each service listens on port `2222` inside its container. The published ports
are bound to localhost. Other containers on the same Compose network can connect
using the service names `iosxe`, `nxos`, and `ios` on port `2222`.

To start only one platform, inspect logs, or stop the services:

```bash
docker compose up --build -d nxos
docker compose logs -f nxos
docker compose down
```

You can also run the image directly and pass the simulator's CLI arguments:

```bash
docker build -t cisco-show-command-simulators:local .
docker run --rm -p 127.0.0.1:2223:2222 cisco-show-command-simulators:local --platform nxos --username admin --password admin
```

The image includes both command catalog files. Rebuild it after changing a catalog.
All Docker services use the default `admin` / `admin` lab credentials.

## Start a Simulator

IOS-XE:

```bash
python cisco_ssh_simulator.py --platform iosxe --host 127.0.0.1 --port 2222
```

NX-OS:

```bash
python cisco_ssh_simulator.py --platform nxos --host 127.0.0.1 --port 2223
```

Legacy IOS fixture:

```bash
python cisco_ssh_simulator.py --platform ios --host 127.0.0.1 --port 2224
```

Default local credentials:

- username: `admin`
- password: `admin`

These credentials are simulator-only defaults, not production device credentials.

## Test with SSH

```bash
ssh -p 2222 admin@127.0.0.1 "show version"
ssh -p 2222 admin@127.0.0.1 "show interfaces status"
ssh -p 2223 admin@127.0.0.1 "show vpc"
```

To use an interactive terminal:

```bash
ssh -p 2222 admin@127.0.0.1
```

The shell supports command echo, backspace, Ctrl+C, terminal resize, paging/width
setup commands, and logout. Unknown commands, including configuration and
destructive commands, return a Cisco-style error. Netmiko can use the appropriate
`cisco_ios`, `cisco_xe`, or `cisco_nxos` device type with the simulator port.
The generated host key changes on restart; use the current simulator key in
the lab client's trust store.

## Data Files

The IOS-XE and NX-OS simulators load command outputs from:

- `100_top_show_commands_output_cisco_iosxe.txt`
- `100_top_show_commands_output_cisco_nxos.txt`

The catalogs use documentation-range IP addresses, synthetic hardware addresses,
lab interface descriptions and VLAN identifiers, and generic login banners.
The memory and system log samples have also been replaced with synthetic output.
Standard protocol addresses, default/reserved VLANs, and vendor information are retained.

Keep these files sanitized. Do not add real passwords, tokens, private keys, public IPs, or sensitive customer data.

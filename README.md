# Cisco Show Command Simulators

Local SSH simulators for Cisco IOS, IOS-XE, and NX-OS read-only diagnostics.
Supports both SSH exec requests and interactive PTY/shell connections with Cisco prompts.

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

Keep these files sanitized. Do not add real passwords, tokens, private keys, public IPs, or sensitive customer data.

import paramiko
import pytest

from cisco_ssh_simulator import CiscoCommandSimulator, PROFILES, SimulatorServer


def test_iosxe_catalog_loads_show_version():
    result = CiscoCommandSimulator(PROFILES["iosxe"]).execute("show version")

    assert result.exit_status == 0
    assert "Cisco IOS XE Software" in result.stdout
    assert "SIM" in CiscoCommandSimulator(PROFILES["iosxe"]).execute("show inventory").stdout


def test_nxos_catalog_loads_show_version():
    result = CiscoCommandSimulator(PROFILES["nxos"]).execute("show version")

    assert result.exit_status == 0
    assert "Cisco Nexus Operating System" in result.stdout


def test_iosxe_accepts_common_interface_aliases():
    simulator = CiscoCommandSimulator(PROFILES["iosxe"])

    canonical = simulator.execute("show interfaces status")
    assert simulator.execute("show interface status").stdout == canonical.stdout
    assert simulator.execute("show int status").stdout == canonical.stdout
    assert simulator.execute("sh int status").stdout == canonical.stdout


def test_iosxe_accepts_interface_detail_commands():
    simulator = CiscoCommandSimulator(PROFILES["iosxe"])

    result = simulator.execute("show interface Gi1/0/1")

    assert result.exit_status == 0
    assert "GigabitEthernet1/0/1 is up" in result.stdout
    assert "GigabitEthernet1/0/2 is up" not in result.stdout


def test_iosxe_accepts_running_config_interface_commands():
    simulator = CiscoCommandSimulator(PROFILES["iosxe"])

    result = simulator.execute("show run interface Gi1/0/1")

    assert result.exit_status == 0
    assert "interface GigabitEthernet1/0/1" in result.stdout
    assert "description lab-port-01" in result.stdout
    assert "interface GigabitEthernet1/0/2" not in result.stdout


def test_iosxe_accepts_common_mac_aliases():
    simulator = CiscoCommandSimulator(PROFILES["iosxe"])

    canonical = simulator.execute("show mac address-table")
    assert simulator.execute("show mac address table").stdout == canonical.stdout
    assert simulator.execute("show mac table").stdout == canonical.stdout
    assert simulator.execute("sh mac table").stdout == canonical.stdout


def test_nxos_accepts_common_interface_aliases():
    simulator = CiscoCommandSimulator(PROFILES["nxos"])

    canonical = simulator.execute("show interface status")
    assert simulator.execute("show interfaces status").stdout == canonical.stdout
    assert simulator.execute("show int status").stdout == canonical.stdout
    assert simulator.execute("sh int status").stdout == canonical.stdout


def test_unknown_command_is_rejected():
    result = CiscoCommandSimulator(PROFILES["nxos"]).execute("write erase")

    assert result.exit_status == 1
    assert "% Invalid input detected" in result.stderr


@pytest.mark.parametrize("platform,vlan,interface", [
    ("iosxe", 368, "Gi1/0/1"),
    ("nxos", 305, "Eth1/1"),
])
def test_sanitized_vlan_references_are_consistent(platform, vlan, interface):
    simulator = CiscoCommandSimulator(PROFILES[platform])

    assert f"switchport access vlan {vlan}" in simulator.execute("show running-config").stdout
    assert f"Access Mode VLAN: {vlan}" in simulator.execute("show interfaces switchport").stdout
    vlan_output = simulator.execute("show vlan brief").stdout
    assert any(line.startswith(f"{vlan} ") and interface in line for line in vlan_output.splitlines())
    assert f"VLAN{vlan:04d}" in simulator.execute("show spanning-tree").stdout


@pytest.mark.parametrize("platform,version", [
    ("ios", b"Cisco IOS Software"),
    ("iosxe", b"Cisco IOS XE Software"),
    ("nxos", b"Cisco Nexus Operating System"),
])
def test_interactive_shell_and_exec_authentication(platform, version):
    server = SimulatorServer(platform=platform, host="127.0.0.1", port=0).start()
    client = paramiko.SSHClient()
    client.get_host_keys().add(
        f"[127.0.0.1]:{server.port}", server._host_key.get_name(), server._host_key,
    )
    try:
        with pytest.raises(paramiko.AuthenticationException):
            client.connect("127.0.0.1", port=server.port, username="admin",
                           password="invalid", look_for_keys=False, allow_agent=False, timeout=5)
        client.close()
        client.connect("127.0.0.1", port=server.port, username="admin",
                       password="admin", look_for_keys=False, allow_agent=False, timeout=5)
        _, stdout, stderr = client.exec_command("show version")
        assert version in stdout.read()
        assert stdout.channel.recv_exit_status() == 0
        assert not stderr.read()

        with client.invoke_shell(term="xterm", width=80, height=24) as shell:
            shell.settimeout(5)
            prompt = server.profile.prompt.encode()

            def read_prompt():
                output = b""
                while not output.endswith(prompt):
                    chunk = shell.recv(65536)
                    assert chunk, "Terminal closed before prompt"
                    output += chunk
                return output

            assert read_prompt() == prompt
            shell.resize_pty(width=100, height=40)
            shell.sendall(b"terminal width 511\r\n")
            assert read_prompt() == b"terminal width 511\r\n" + prompt
            shell.sendall(b"show versiox\x7fn\r")
            assert version in read_prompt()
            shell.sendall(b"write erase\n")
            assert b"% Invalid input detected" in read_prompt()
            shell.sendall(b"unfinished\x03")
            assert b"^C" in read_prompt()
            shell.sendall(b"logout\r")
            assert shell.recv_exit_status() == 0
    finally:
        client.close()
        server.stop()

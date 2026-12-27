FROM python:3.13-slim

WORKDIR /app

COPY pyproject.toml README.md cisco_ssh_simulator.py ./
RUN python -m pip install --no-cache-dir .

COPY 100_top_show_commands_output_cisco_iosxe.txt 100_top_show_commands_output_cisco_nxos.txt ./

USER 10001:10001
EXPOSE 2222
STOPSIGNAL SIGINT

ENTRYPOINT ["python", "-u", "/app/cisco_ssh_simulator.py", "--host", "0.0.0.0"]
CMD ["--platform", "iosxe"]

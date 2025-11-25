import getpass
import os
import sys

try:
    import paramiko
except ImportError:
    print("This example uses the 'paramiko' library. Install it with:")
    print("  pip install paramiko")
    sys.exit(1)


def main():
    host = os.environ.get("KALI_HOST", "127.0.0.1")
    port = int(os.environ.get("KALI_PORT", "2222"))
    username = os.environ.get("KALI_USER", "kali")
    password = os.environ.get("KALI_PASSWORD", "kali")

    command = os.environ.get("KALI_COMMAND", "nmap -sV localhost")

    print(f"Connecting to {host}:{port} as {username} ...")

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        client.connect(hostname=host, port=port, username=username, password=password)
    except Exception as exc:
        print(f"Failed to connect via SSH: {exc}")
        sys.exit(1)

    print(f"Running command: {command}")
    stdin, stdout, stderr = client.exec_command(command)

    output = stdout.read().decode("utf-8", errors="replace")
    err_output = stderr.read().decode("utf-8", errors="replace")

    print("=== STDOUT ===")
    print(output)

    if err_output.strip():
        print("=== STDERR ===")
        print(err_output)

    client.close()


if __name__ == "__main__":
    main()

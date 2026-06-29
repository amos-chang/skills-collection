# VPS Sandbox Command Templates

Copy-paste templates from the 2026-06-19 session. Adapt VPS_IP, PASSWORD, and remote paths.

## SSH via execute_code (base pattern)

```python
from hermes_tools import terminal
PW = 'YOUR_PASSWORD'
IP = '192.227.219.253'
r = terminal(f"sshpass -p '{PW}' ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 root@{IP} 'COMMAND'", timeout=10)
```

## Base64 Python remote execution

```python
from hermes_tools import terminal
import base64

PW = 'YOUR_PASSWORD'
IP = '192.227.219.253'

python_script = """
# Your Python code here
print('DONE')
"""

b64 = base64.b64encode(python_script.encode()).decode()
r = terminal(f"sshpass -p '{PW}' ssh -o StrictHostKeyChecking=no -o ConnectTimeout=15 root@{IP} 'echo {b64} | base64 -d | python3'", timeout=20)
print(r.get("output", ""))
```

## Daemonize a process (xray example)

```python
from hermes_tools import terminal
import base64

PW = 'YOUR_PASSWORD'
IP = '192.227.219.253'

daemon_script = """import subprocess, os
p = subprocess.Popen(
    ['/usr/local/bin/xray', 'run', '-config', '/usr/local/etc/xray/config.json'],
    stdout=open('/tmp/xray.log', 'w'),
    stderr=subprocess.STDOUT,
    start_new_session=True
)
print(f'PID={p.pid}')
"""

b64 = base64.b64encode(daemon_script.encode()).decode()
r = terminal(f"sshpass -p '{PW}' ssh -o StrictHostKeyChecking=no -o ConnectTimeout=15 root@{IP} 'echo {b64} | base64 -d | python3'", timeout=15)
print(r.get("output", ""))
```

## Clear apt/dpkg locks

```python
from hermes_tools import terminal
import base64

PW = 'YOUR_PASSWORD'
IP = '192.227.219.253'

kill_locks_script = """import os, signal, subprocess, time

r = subprocess.run(['pgrep', '-a', 'unattended'], capture_output=True, text=True)
for line in r.stdout.strip().split('\\\\n'):
    if line:
        try: os.kill(int(line.split()[0]), signal.SIGKILL)
        except: pass

r2 = subprocess.run(['pgrep', 'apt'], capture_output=True, text=True)
for pid_str in r2.stdout.strip().split('\\\\n'):
    if pid_str:
        try: os.kill(int(pid_str), signal.SIGKILL)
        except: pass

time.sleep(1)

for f in ['/var/lib/dpkg/lock-frontend', '/var/lib/dpkg/lock', '/var/lib/apt/lists/lock']:
    try: os.remove(f)
    except: pass

subprocess.run(['systemctl', 'stop', 'unattended-upgrades'], capture_output=True)
print('LOCKS_CLEARED')
"""

b64 = base64.b64encode(kill_locks_script.encode()).decode()
r = terminal(f"sshpass -p '{PW}' ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 root@{IP} 'echo {b64} | base64 -d | python3'", timeout=15)
print(r.get("output", ""))
```

## WireGuard server setup template

```python
from hermes_tools import terminal
import base64

PW = 'YOUR_PASSWORD'
IP = '192.227.219.253'

wg_setup = """import subprocess, os

server_priv = subprocess.run(['wg', 'genkey'], capture_output=True, text=True).stdout.strip()
server_pub = subprocess.run(['wg', 'pubkey'], input=server_priv, capture_output=True, text=True).stdout.strip()
client_priv = subprocess.run(['wg', 'genkey'], capture_output=True, text=True).stdout.strip()
client_pub = subprocess.run(['wg', 'pubkey'], input=client_priv, capture_output=True, text=True).stdout.strip()
psk = subprocess.run(['wg', 'genpsk'], capture_output=True, text=True).stdout.strip()

print(f'SERVER_PRIV={server_priv}')
print(f'SERVER_PUB={server_pub}')
print(f'CLIENT_PRIV={client_priv}')
print(f'CLIENT_PUB={client_pub}')
print(f'PSK={psk}')

server_conf = f'''[Interface]
PrivateKey = {server_priv}
Address = 10.66.66.1/24
ListenPort = 52056
PostUp = iptables -A FORWARD -i wg0 -j ACCEPT; iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE
PostDown = iptables -D FORWARD -i wg0 -j ACCEPT; iptables -t nat -D POSTROUTING -o eth0 -j MASQUERADE

[Peer]
PublicKey = {client_pub}
PresharedKey = {psk}
AllowedIPs = 10.66.66.2/32
'''

os.makedirs('/etc/wireguard', exist_ok=True)
with open('/etc/wireguard/wg0.conf', 'w') as f:
    f.write(server_conf)
os.chmod('/etc/wireguard/wg0.conf', 0o600)

with open('/etc/sysctl.conf', 'a') as f:
    f.write('\\\\nnet.ipv4.ip_forward = 1\\\\nnet.ipv6.conf.all.forwarding = 1\\\\n')
subprocess.run(['sysctl', '-p'], capture_output=True)

print('SETUP_DONE')
"""

b64 = base64.b64encode(wg_setup.encode()).decode()
r = terminal(f"sshpass -p '{PW}' ssh -o StrictHostKeyChecking=no -o ConnectTimeout=15 root@{IP} 'echo {b64} | base64 -d | python3'", timeout=20)
print(r.get("output", ""))
```

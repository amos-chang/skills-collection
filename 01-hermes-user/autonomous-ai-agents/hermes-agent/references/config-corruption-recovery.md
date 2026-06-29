# Config YAML Corruption & Recovery

## The Problem

`read_file` returns content with **line-number prefixes** baked in:

```
   236|  memory_char_limit: 2200
   237|  memory_enabled: true
```

Writing this directly with `write_file` embeds the line numbers into the actual file, corrupting the YAML.

## Real Transcript

### Trigger

User asked to double `memory_char_limit` from 2200 to 4400.

### First attempt (corruption)

```python
# This is WRONG — read_file output has line numbers baked in
r = read_file('/path/config.yaml')
content = r['content']              # content has "  236|  key: value" lines
content = content.replace('...')    # line numbers still there
write_file('/path/config.yaml', content)  # WRITES THE LINE NUMBERS INTO THE FILE
```

### Detection

`grep` showed `memory_char_limit: 4400` so it looked correct, but `read_file` revealed every line now had duplicated line numbers:

```
   234|   234|  require_mention: true
   235|   235|memory:
   236|   236|  memory_char_limit: 4400
```

The YAML parser would also fail if checked.

### Recovery

Strip the line-number prefix with regex:

```python
import re

# Read the corrupted file via terminal(cat) to get raw bytes
r = terminal("cat /path/config.yaml")
raw = r['output']

# Strip line-number prefix: optional spaces + digits + "|"
lines = raw.split('\n')
clean_lines = []
for line in lines:
    line = line.rstrip('\r')
    match = re.match(r'^\s*\d+\|(.*)', line)
    if match:
        clean_lines.append(match.group(1))
    else:
        clean_lines.append(line)

clean_content = '\n'.join(clean_lines)
write_file('/path/config.yaml', clean_content)
```

## Prevention

1. **Never write `read_file` output back directly.** The line-number prefix is display formatting.
2. **Use `terminal(cat)` to read raw file content** when you intend to modify and write back.
3. **Use `execute_code` (Python `open()`) to read raw bytes** — this gives you the actual file content.
4. **Verify after write** — read back with `read_file` and check line 1 doesn't start with `1|`.
5. **Prefer `hermes config set section.key value`** when available — it handles formatting correctly.

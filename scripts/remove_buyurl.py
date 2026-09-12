import re

# 读取文件
with open('seed_sample_data.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 移除所有 buy_url 行
content = re.sub(r'\s*["\']buy_url["\']\s*:\s*["\'][^"\']*["\'],?\s*', '', content)

# 写入文件
with open('seed_sample_data.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('buy_url字段已移除')
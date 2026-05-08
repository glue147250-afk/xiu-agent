#!/usr/bin/env python3
import subprocess
import re

def osascript(script):
    """Run AppleScript - stdout is always UTF-8"""
    r = subprocess.run(['osascript'], input=script, capture_output=True, text=True, encoding='utf-8')
    return r.stdout.strip()

# Step 1: 取得所有目標備忘錄的 ID 和名稱
list_script = '''
tell application "Notes"
    set iCloudAcc to account "iCloud"
    set output to ""
    repeat with n in (every note of folder "日常執行事項" of iCloudAcc)
        set output to output & (id of n) & "|||" & (name of n) & return
    end repeat
    repeat with n in (every note of folder "志工活動" of iCloudAcc)
        if (name of n) contains "確認國際志工團行政組的任務" then
            set output to output & (id of n) & "|||" & (name of n) & return
        end if
    end repeat
    return output
end tell
'''

raw = osascript(list_script)
notes = []
for line in raw.strip().split('\n'):
    if '|||' not in line:
        continue
    note_id, note_name = line.split('|||', 1)
    notes.append({'id': note_id.strip(), 'name': note_name.strip()})

print(f"讀到 {len(notes)} 篇備忘錄")

# Step 2: 逐篇抓 body（透過 osascript stdout，確保 UTF-8）
def get_note_body(note_id):
    script = f'''
tell application "Notes"
    set n to note id "{note_id}" of account "iCloud"
    return body of n
end tell
'''
    return osascript(script)

def extract_lines(html):
    """把 Notes HTML 轉成乾淨文字行"""
    html = re.sub(r'<h1[^>]*>.*?</h1>', '', html, flags=re.DOTALL)
    html = re.sub(r'</div>|</p>|</li>|<br\s*/?>', '\n', html)
    html = re.sub(r'<[^>]+>', '', html)
    for old, new in [('&nbsp;', ' '), ('&amp;', '&'), ('&lt;', '<'), ('&gt;', '>')]:
        html = html.replace(old, new)
    lines = [l.strip() for l in html.split('\n')]
    return [l for l in lines if l and len(l) > 1]

# Step 3: 建立合併 HTML
html_parts = [
    '<h1>每日清單彙整</h1>',
    '<div> </div>',
]

for note in notes:
    body = get_note_body(note['id'])
    if not body:
        print(f"⚠️  跳過（無內容）：{note['name']}")
        continue

    lines = extract_lines(body)
    clean_name = re.sub(r'^[★☆]+\s*', '', note['name'])
    print(f"✅ 處理：{clean_name}（{len(lines)} 行）")

    html_parts.append(f'<h2>{clean_name}</h2>')
    for line in lines:
        html_parts.append(f'<div>• {line}</div>')
    html_parts.append('<div> </div>')

merged_html = '\n'.join(html_parts)

# Step 4: 建立合併備忘錄（用 Python 寫 UTF-8 暫存檔給 AppleScript 讀）
with open('/tmp/merged_daily.html', 'w', encoding='utf-8') as f:
    f.write(merged_html)

create_script = '''
tell application "Notes"
    set iCloudAcc to account "iCloud"
    if not (exists folder "每日清單" of iCloudAcc) then
        make new folder at iCloudAcc with properties {name: "每日清單"}
    end if
    set fRef to open for access POSIX file "/tmp/merged_daily.html"
    set mergedHtml to read fRef as «class utf8»
    close access fRef
    make new note at folder "每日清單" of iCloudAcc with properties {body: mergedHtml}
    return "OK"
end tell
'''

result = osascript(create_script)
print(f"\n建立合併備忘錄：{result}")

if result == "OK":
    # Step 5: 刪除原始備忘錄
    for note in notes:
        del_script = f'tell application "Notes" to delete (note id "{note["id"]}" of account "iCloud")'
        osascript(del_script)
        print(f"🗑️  刪除：{note['name']}")
    print(f"\n✅ 完成！{len(notes)} 篇已合併到「每日清單」資料夾")
else:
    print("❌ 建立備忘錄失敗，原始備忘錄保留。")

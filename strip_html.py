import sys
import re

html = sys.stdin.read()
# Replace </div> and </p> and </li> with newline
text = re.sub(r'</div>|</p>|</li>|<br\s*/?>', '\n', html)
# Remove all remaining HTML tags
text = re.sub(r'<[^>]+>', '', text)
# Decode common HTML entities
text = text.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&#xA;', '\n')
# Clean up multiple blank lines
text = re.sub(r'\n{3,}', '\n\n', text)
print(text.strip())

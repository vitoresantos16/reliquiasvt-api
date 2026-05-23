import sqlite3

# 1. Connect to the database
conn = sqlite3.connect('reliquias_vt.db')
cursor = conn.cursor()

# 2. Execute the delete command
cursor.execute("DELETE FROM usuario")

# 3. Save changes and close
conn.commit()
conn.close()
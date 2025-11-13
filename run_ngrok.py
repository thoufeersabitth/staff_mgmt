from pyngrok import ngrok
import os
import time

# set auth token
ngrok.set_auth_token("YOUR_NGROK_AUTHTOKEN")

# start Django server in new window
os.system("start cmd /k python manage.py runserver 8000")
time.sleep(2)  # server start aakunnathinu samayam kodukkuka

# open ngrok tunnel
url = ngrok.connect(8000, pyngrok_path=r"C:\ngrok\ngrok.exe")
print("Public URL:", url)

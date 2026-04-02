import requests

try:
    res = requests.post('http://dat.taydo.store:55/view/LoadPhienSQL.php', data={'IDHV': '313|92005-20220620103407270|1'})
    with open('tmp_output.html', 'w', encoding='utf-8') as f:
        f.write(res.text)
    print("Success")
except Exception as e:
    print(f"Error: {e}")

"""
브라우저만으로 유튜브 refresh token 발급 → GitHub Secret 자동 저장
GitHub Actions의 '유튜브 업로드 최초 연결' 워크플로에서 실행됩니다.
필요 Secrets: YT_CLIENT_ID, YT_CLIENT_SECRET, GH_PAT
"""
import os, sys, requests
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kakao_notify import save_github_secret

REDIRECT = "http://localhost"
code = os.environ.get("YT_CODE", "").strip()
if "code=" in code:                       # 주소 전체를 붙여 넣어도 동작
    code = code.split("code=", 1)[1].split("&", 1)[0]
code = requests.utils.unquote(code)
r = requests.post("https://oauth2.googleapis.com/token", data={
    "grant_type": "authorization_code", "code": code, "redirect_uri": REDIRECT,
    "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"]}, timeout=30)
if r.status_code != 200:
    print("❌ 토큰 발급 실패:", r.json().get("error_description", r.text))
    print("   코드는 1회용이며 몇 분 안에 써야 합니다. 동의 주소를 다시 열어 새 코드로 실행하세요.")
    sys.exit(1)
tok = r.json()
if "refresh_token" not in tok:
    print("❌ refresh token이 오지 않았습니다. 동의 주소에 access_type=offline&prompt=consent 가 있는지 확인하세요.")
    sys.exit(1)
if "youtube.upload" not in tok.get("scope", ""):
    print("❌ 유튜브 업로드 권한이 허용되지 않았습니다. 동의 화면에서 권한 체크박스를 선택하세요.")
    sys.exit(1)
save_github_secret("YT_REFRESH_TOKEN", tok["refresh_token"])
print("✅ YT_REFRESH_TOKEN 을 GitHub Secrets에 저장했습니다. (권한: 유튜브 업로드)")

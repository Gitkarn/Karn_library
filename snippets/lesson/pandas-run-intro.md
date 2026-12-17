이 강의는 외부 라이브러리 pandas를 씁니다. NumPy와 같은 설치 공간(가상환경)에서 `requirements-data.txt`로 고정한 버전을 설치하면 되고, 이미 NumPy 강의에서 만들었다면 아래 설치 명령을 한 번 더 실행하면 pandas도 들어옵니다. 저장소를 내려받은 폴더(저장소 루트)에서 다음처럼 준비합니다. 다음에 다시 실행할 때는 `source .venv/bin/activate`만 다시 하면 됩니다.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-data.txt
```

Windows PowerShell에서는 둘째 줄 대신 `.venv\Scripts\Activate.ps1`을 실행합니다. 명령 이름이 `python3`가 아니면 `python`이나 `py`를 씁니다. `.venv` 폴더는 저장소가 무시합니다.

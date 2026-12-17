이 과정은 외부 라이브러리 NumPy를 씁니다(머신러닝 20강은 scikit-learn도 쓰며 같은 설치 명령에 들어 있어 설치가 조금 더 큽니다). 파이썬 입문과 달리 설치가 한 번 필요하며, Python 3.12 이상이면 됩니다. 저장소를 내려받은 폴더(저장소 루트)에서 이 저장소 전용 설치 공간(가상환경)을 만들고 고정한 버전을 설치합니다. 다음에 다시 실행할 때는 `source .venv/bin/activate`만 다시 하면 됩니다.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-data.txt
```

Windows PowerShell에서는 둘째 줄 대신 `.venv\Scripts\Activate.ps1`을 실행합니다. 명령 이름이 `python3`가 아니면 `python`이나 `py`를 씁니다. `.venv` 폴더는 저장소가 무시합니다.

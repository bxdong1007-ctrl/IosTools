chcp 65001
pip install pyinstaller requests

pyinstaller ^
-F ^
-w ^
--name "Ios安装工具_v1.0" ^
--add-data "tools;tools" ^
--hidden-import=charset_normalizer ^
--hidden-import=chardet ^
--hidden-import=encodings.utf_8 ^
--hidden-import=encodings.gbk ^
main.py

pause
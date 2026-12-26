#!/bin/bash
python3 -m py_compile phong_ve.py && git add . && git commit -m "Update bot" && git push -f

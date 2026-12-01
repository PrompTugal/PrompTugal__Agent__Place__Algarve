#!/bin/bash
cd /home/user/tools
python3 news.py > news.log 2>&1
python3 towns.py > towns.log 2>&1
python3 councils.py > councils.log 2>&1
python3 signals.py > signals.log 2>&1
python3 merge2.py > merge2.log 2>&1
echo done > morning3.done

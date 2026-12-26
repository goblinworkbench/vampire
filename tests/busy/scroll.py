import time,sys,shutil
jobs=['reconcile','render','index','transcribe','check','summarize','compile','proofread','mix','cache','repaint','convert']
messages=['split transcript at silence','checking references','retry in 2s','wrote preview frames','reviewed 37 files','waiting for a worker','resumed at chapter 4','loaded page from cache','checking the previous fix','restored snapshot','rerunning failed tests','added more tests','requesting more context','waiting for memory','dispatching 4 jobs','optimizing the optimizer','asking for less memory','asking again','starting another agent','reading documentation']
i=0
print('\033[?25l',end='')
while True:
    n=i%12
    suffix=messages[(i*7+3)%len(messages)]
    t=17*60+42+i//6
    print(f'\033[38;2;109;133;155m22:{t//60%60:02d}:{t%60:02d}  \033[3{[6,5,4,3,2][n%5]}m● agent-{(n*7+1):02d}\033[0m  {jobs[n]:<11}  \033[3{3 if "wait" in suffix or "retry" in suffix else 7}m{suffix}\033[0m',flush=True)
    i+=1
    if i>=55: time.sleep((.16,.26,.055,.44,.15,.24,.46)[i%7])

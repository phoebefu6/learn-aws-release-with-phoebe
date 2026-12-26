"""Session 5: a written repair that runs by itself, limits for it, and an event that starts it. Systems Manager."""
from pagelib import *
f1 = fig("va", 320, "An alarm starts. An event starts the written repair. The repair asks three questions: do we know this problem, are many servers affected, and did we try it twice already. If all is well, it restarts one server. If not, it stops and calls a person.",
 "three questions stand between the alarm and the restart",
 R(30,120,130,64,C["soft"])+R(215,120,130,64)+R(400,50,200,204,C["t50"])+"".join(R(418,82+i*56,164,42) for i in range(3))+R(690,70,160,64,C["warm"])+R(690,190,160,64,"#FFFFFF",True)
 +A("va","M164 152 L210 152")+A("va","M349 152 L395 152")+A("va","M604 120 L685 104")+A("va","M604 190 L685 218"),
 T("vaH",46,148,"Alarm")+T("vaS",46,168,"mill-1 is stuck")+T("vaH",231,148,"Event")+T("vaS",231,168,"EventBridge")+T("vaA",418,72,"WRITTEN REPAIR")
 +T("vaS",432,108,"Do we know this?")+T("vaS",432,164,"Only a few servers?")+T("vaS",432,220,"Fewer than two tries?")+T("vaH",706,98,"Restart it")+T("vaS",706,118,"one in each clinic")+T("vaH",706,218,"Call a person")+T("vaS",706,238,"and touch nothing")
 +T("vaA",620,92,"YES")+T("vaA",620,234,"NO")+T("vaS",30,300,"Without the three questions, the alarm goes straight to the restart."),21)
srv = lambda x, y, f, d=False: R(x, y, 42, 34, f, d)
f2 = fig("vb", 310, "Twelve servers in four clinics get an update. Above, all twelve at once: five fail, and Mill Lane has one server left. Below, in waves of one server for each clinic: two fail in the first wave, the update stops, and eight servers are untouched.",
 "from the drill: the same update, two ways",
 "".join(srv(190+c*160+i*50,70,"#FFFFFF" if (c,i) in ((0,0),(0,1),(2,0),(2,2),(3,2)) else C["warm"],(c,i) in ((0,0),(0,1),(2,0),(2,2),(3,2))) for c in range(4) for i in range(3))
 +"".join(srv(190+c*160+i*50,180,("#FFFFFF" if c in (0,2) else C["warm"]) if i==0 else C["soft"],i==0 and c in (0,2)) for c in range(4) for i in range(3)),
 "".join(T("vbA",190+c*160,50,n) for c,n in enumerate(("MILL LANE","STATION VIEW","HARBOUR ROAD","PARK GATE")))+T("vbH",30,86,"All at once")+T("vbS",30,106,"5 failed")+T("vbH",30,196,"In waves")+T("vbS",30,216,"2 failed, then stop")
 +T("vbS",30,280,"Dashed: failed. Mint: updated. Blue: still the old, working version."),29)
BOOK = '''schemaVersion: "0.3"
assumeRole: "{{ RepairRole }}"
parameters:
  InstanceId: { type: String }
  RepairRole: { type: String }
mainSteps:
  - name: restart
    action: aws:runCommand
    inputs:
      DocumentName: AWS-RunShellScript
      InstanceIds: ["{{ InstanceId }}"]
      Parameters:
        commands: ["systemctl restart waiting-room"]
    onFailure: Abort
  - name: check
    action: aws:runCommand
    inputs:
      DocumentName: AWS-RunShellScript
      InstanceIds: ["{{ InstanceId }}"]
      Parameters:
        commands: ["sleep 20; systemctl is-active waiting-room"]
    onFailure: Abort
    isEnd: true'''
MANY = '''aws ssm start-automation-execution \\
  --document-name restart-waiting-room \\
  --target-parameter-name InstanceId \\
  --targets Key=tag:Program,Values=waiting-room \\
  --max-concurrency 1 --max-errors 0 \\
  --parameters RepairRole=ROLE-ARN'''
desc = "Session 5 of 6. Write a repair that runs by itself, give it limits, and let it call a person when it does not help. AWS Systems Manager, updates in waves and events. Ends with a 25-minute Python drill."
body = intro("The program behind the screens in the waiting rooms runs on 12 old servers, and it gets stuck. So a colleague wrote a small automatic repair: if there is an alarm, restart the server. It worked for months. Then, one night, the database did not answer for a short time. All 12 servers got an alarm, and all 12 restarted, again and again.",
 "An automatic repair that does the simple work, never stops a whole clinic, and calls you only when it matters.")
body += part(1,"written repairs","Write the repair down",5,f'''<p class="lede">If you do the same thing for the third time at night, write it down so that a computer can do it. In AWS Systems Manager, such a file is called a <strong>runbook</strong>. It has steps, and AWS writes down who started it, when, and how it ended.</p>
{f1}
{card("live","What a good repair looks like",2,"<ol><li>It does <strong>one</strong> thing, and only for a problem that you understand.</li><li>It checks afterwards if the problem is gone.</li><li>You can run it twice without harm.</li><li>It has its own role, with only the rights that it needs.</li><li>It stops and calls somebody when it does not help.</li></ol><p>A repair does not find the reason. If it runs every night, it hides a fault that somebody should repair for good. So count how often it runs.</p>"," open")}
{card("live","No more signing in",1,"<p>To look at a server, you do not need an open door for SSH, and no keys that people lose. <strong>Session Manager</strong> opens a terminal through AWS. The server needs a small program (the SSM Agent) and a role. You can send what people typed to a log.</p>")}
{card("self","A runbook for one server",2,"<div class='prompt-box good'><span class='label'>★ Restart, then check</span>"+esc(BOOK)+"</div><p>The second step is the important one. Without it, the runbook says &quot;success&quot; as soon as the command was sent. This example has not been run on AWS. In the AWS lab, you use another runbook, for a function.</p>")}''')
body += part(2,"limits","Teach it when to stop",5,f'''<p class="lede">A person who restarts the third server stops and thinks: &quot;This cannot be the servers.&quot; An automatic repair does not think. You have to write this thought down for it.</p>
<p><strong>Try it.</strong> Four nights, four problems. Which limits give you four quiet nights?</p>
<div class="lp-box" id="repair-lab"></div>
{card("live","Four limits",2,tbl(("Limit","It stops"),[("One in each clinic at the same time","A repair that is worse than the problem"),("If many have an alarm: hands off","Restarting servers when the database is the reason"),("Two tries in one hour","A repair that never helps, and that nobody hears about"),("Only problems on the list","A guess at three in the morning")])+"<p>For one runbook on many servers, Systems Manager has two of them ready: <code>max-concurrency</code> (how many at once) and <code>max-errors</code> (when to stop). With <code>max-errors</code> 0, it stops after the first failure. The other limits are yours to write.</p>"," open")}
{f2}
{card("live","Updates are repairs too",2,"<p><strong>Patch Manager</strong> installs security updates on servers. A <strong>patch baseline</strong> says which ones. In many ready baselines, an update is allowed 7 days after it came out. This gives you a week in which other people find the bad ones.</p><p>Do the test servers first, then one server in each clinic, then the rest. This is the third time that you see this idea: patients in session 3, accounts in session 4, servers now.</p>")}
{card("self","One command for many servers",1,"<div class='prompt-box good'><span class='label'>★ One after the other, stop at the first failure</span>"+esc(MANY)+"</div><p>The servers are found by a tag, so a new server is included without a change. Check that nobody can put this tag on the wrong server. This command has not been run.</p>")}''')
body += part(3,"events that start a repair","Who presses the button?",5,f'''<p class="lede">When the state of an alarm changes, CloudWatch sends an event. <strong>EventBridge</strong> can catch it and start a runbook. Now nobody has to be awake.</p>
{card("live","Which repairs may run alone?",2,tbl(("The repair","Who starts it"),[("Easy to undo, and only one server: restart, delete old log files","The event"),("Hard to undo, or for everybody: move the database, block an address","A person, after a look"),("You have never tried it","Nobody. Try it by day first")])+"<p>For the middle row, a runbook can wait for a person with the step <code>aws:approve</code>. By default, it waits for 7 days. For a repair at night, set a much shorter time, and say what happens if nobody answers.</p>"," open")}
{card("live","Two helpers can fight each other",1,"<p>During a release, CodeDeploy goes back when the alarm starts. If your own repair also goes back at the same moment, both change the same thing. So let your repair ask first: is somebody already working on this? You will do this in the AWS lab.</p>")}
{card("self","Tools that you may read about",1,"<p>Two parts of Systems Manager, <strong>Incident Manager</strong> and <strong>Change Manager</strong>, no longer accept new customers. Older practice questions may still name them. <strong>OpsCenter</strong> collects open problems in one list.</p><p>"+lk("learn-data-reliability-with-phoebe","Data Reliability")+", session B4, shows how to write a repair guide for people. You need that one first: it becomes your runbook.</p>")}
{real("Tell people that a robot is working.","If a server restarts by itself, somebody in the clinic will see a black screen and call you. Send a short line to the team's channel each time: which server, which repair, did it help. This is also how you notice that it runs too often.")}''')
body += drill(5,"A repair that knows when to stop","You get one night of alarms from 12 servers. The old repair restarted each of them, every time. Write a better one, and an update that stops in time. Work without AI the first time.",[
 step("<strong>Look before you code (3 min).</strong> Open <code>starter/session-05/alarms.csv</code>. Find the server that has the same problem four times, and the moment when all of them have it. What would you do as a person?"),
 fails(5),
 step("<strong>Fill in <code>drill.py</code>, one function at a time (17 min).</strong> <code>decide</code> is the important one. The order of the questions matters.","★ The five functions","waves(servers, keep)            each clinic keeps some servers\nrollout(groups, update, most)   stop after too many failures\nrecent(log, now, minutes)       what happened just before\ndecide(alarm, log, limits)      repair, wait or ask\nnight(alarms, limits)           the whole night"),
 step("<strong>Print the report (1 min).</strong> Run <code>python3 drill.py</code>. The old way never calls anybody. Why is this not good news?","★ What you should see",report(5)),
 step("<strong>Tell the team (3 min).</strong> Out loud, in under a minute: what may the robot do alone from tonight, and when will it wake you? Then stop the timer.")],
 tip("One good answer.",'"From tonight, the robot may restart one server in each clinic, and delete old log files. It tries twice. If four servers have a problem at the same time, it touches nothing and calls me, because then it is probably the database. Last night, this would have been 7 repairs instead of 46, and three calls. One of these calls is about station-2: a restart helps it for 15 minutes only, and I want somebody to look at it by day."')
 +answer(5,"def waves")
 +card("self","Stretch: when the first four arrive",10,"<p>Look at 02:05 in your log. The rule needs four servers to see that something bigger is wrong. Before that, it had already started one repair. Is this acceptable? Try <code>many</code> = 2 and 3. What gets better, and which normal night gets worse?</p>"))
body += ending(5,["<strong>Repeat the drill in a week</strong> from a blank <code>drill.py</code>. Aim to beat your time.","<strong>Do it once with an AI assistant.</strong> Ask it for an automatic restart script. Which limits does it add without being asked?","<strong>Write down one repair from your work</strong> in five steps. Which step still needs a person, and why?"],
 [(1,"The database is away for ten minutes. All 12 servers have an alarm, and your robot restarts all of them. Which limit was missing?",["Two tries in one hour","Hands off if many servers have an alarm at the same time","Seven days before an update","A role for the runbook"],"One problem on many servers usually has another cause. Restarting them makes the night longer."),
  (3,"You start a runbook for 50 servers with max-concurrency 5 and max-errors 0. The second server fails. What happens?",["All 50 are done, and you get a list","The failed one is tried again for ever","The 48 others are undone","No new servers are started"],"With 0, it stops sending after the first failure. Servers that have already started are finished."),
  (2,"A robot restarts the same server every 16 minutes, all night. In the morning, everything is green. What is the problem?",["There is none","The server is too small for a robot","A fault is hidden, and nobody knows about it","The alarm is too sensitive"],"Limit the tries, call somebody by day, and count how often a repair runs.")],
 [(1,"AWS Systems Manager User Guide","Runbooks, how many at once, when to stop, approval, Session Manager, Patch Manager, OpsCenter; read 2026-12-25"),(1,"Amazon EventBridge and CloudWatch guides","The event for a changed alarm, a runbook as target"),(1,"CloudOps Engineer exam guide","Tasks 1.2 and domain 3 in part: automatic repairs, updates"),(1,"DevOps Engineer exam guide","Domains 2 and 5 in part: automation at scale, events"),(0,"State Manager, Inventory, AWS Config rules","Named in the exams, not practised here"),(1,"Brackenhall Clinics","Constructed example. The servers and the night are invented")],
 [("Third time?","Write it down, and let a computer do it."),("Check afterwards","Command sent is not problem gone."),("Many at once","Look somewhere else. Touch nothing."),("Two tries","Then a person."),("Waves","A few, look, then more."),("Count the repairs","A robot can hide a fault.")],
 "The night shift. A release, the network and the data go wrong on the same morning. In the last session, you have one hour, and people are waiting.")
shell(5,'Repair it <span class="accent">without logging in</span>',"A robot that restarts servers is a good helper, until it restarts all of them. This session shows how to write a repair that knows when to stop.",desc,CHIPS,"Write, limit, start",body,scripts=("labs.js",))

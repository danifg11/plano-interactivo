#!/usr/bin/ksh

echo Content-type: text/event-stream
echo Cache-Control: no-cache
echo
echo
t=16
h=38
while true
do
#Sala 2
echo data: T1S2:$t
echo
echo data: H1S2:$h
echo
let t=t+1
echo data: T1S3:$t
echo
echo data: H1S3:$h
echo
let t=t+1
echo data: T1S4:$t
echo
echo data: H1S4:$h
echo
let t=t+1
echo data: T1S5:$t
echo
echo data: H1S5:$h
echo
let t=t+1
echo data: T1S6:$t
echo
echo data: H1S6:$h
echo
let t=t+1
echo data: T1S7:$t
echo
echo data: H1S7:$h
echo
let t=t+1
echo data: T1S8:$t
echo
echo data: H1S8:$h
echo
sleep 2
let t=t+1
let h=h+1
if [ $t -gt 38 ]
then
   t=18
fi
if [ $h -gt 70 ]
then
   h=40
fi
done


# TERMINAL_LOG.md

Output of `kubectl -n haven describe pod -l app=photo-api` before and after fixing `k8s/`.

## Before fixes

```text
Name:             photo-api-65dc54d946-xvbxv
Namespace:        haven
Priority:         0
Service Account:  photo-api
Node:             haven-control-plane/172.18.0.2
Start Time:       Mon, 14 Dec 2026 00:57:27 +0530
Labels:           app=photo-api
                  pod-template-hash=65dc54d946
Annotations:      <none>
Status:           Running
IP:               10.244.0.5
IPs:
  IP:           10.244.0.5
Controlled By:  ReplicaSet/photo-api-65dc54d946
Containers:
  photo-api:
    Container ID:   containerd://939f20b045475324531ccefb91b398cdbfca6a97151b905597852c02b1da0d10
    Image:          haven/photo-api:dev
    Image ID:       sha256:e7fa0a959bbbc1288cfd790fe3c100e7ee5dbd2a25c41d970b6ee28229649785
    Port:           8080/TCP
    Host Port:      0/TCP
    State:          Running
      Started:      Mon, 14 Dec 2026 00:57:28 +0530
    Ready:          False
    Restart Count:  0
    Liveness:       http-get http://:8080/health delay=5s timeout=1s period=5s #success=1 #failure=3
    Readiness:      http-get http://:8080/health delay=0s timeout=1s period=5s #success=1 #failure=3
    Environment:    <none>
    Mounts:
      /var/run/secrets/kubernetes.io/serviceaccount from kube-api-access-lc8n9 (ro)
Conditions:
  Type                        Status
  PodReadyToStartContainers   True 
  Initialized                 True 
  Ready                       False 
  ContainersReady             False 
  PodScheduled                True 
Volumes:
  kube-api-access-lc8n9:
    Type:                    Projected (a volume that contains injected data from multiple sources)
    TokenExpirationSeconds:  3607
    ConfigMapName:           kube-root-ca.crt
    Optional:                false
    DownwardAPI:             true
QoS Class:                   BestEffort
Node-Selectors:              <none>
Tolerations:                 node.kubernetes.io/not-ready:NoExecute op=Exists for 300s
                             node.kubernetes.io/unreachable:NoExecute op=Exists for 300s
Events:
  Type     Reason     Age               From               Message
  ----     ------     ----              ----               -------
  Normal   Scheduled  16s               default-scheduler  Successfully assigned haven/photo-api-65dc54d946-xvbxv to haven-control-plane
  Normal   Pulled     15s               kubelet            spec.containers{photo-api}: Container image "haven/photo-api:dev" already present on machine
  Normal   Created    15s               kubelet            spec.containers{photo-api}: Created container: photo-api
  Normal   Started    15s               kubelet            spec.containers{photo-api}: Started container photo-api
  Warning  Unhealthy  0s (x6 over 14s)  kubelet            spec.containers{photo-api}: Readiness probe failed: HTTP probe failed with statuscode: 404
  Warning  Unhealthy  0s (x3 over 10s)  kubelet            spec.containers{photo-api}: Liveness probe failed: HTTP probe failed with statuscode: 404
  Normal   Killing    0s                kubelet            spec.containers{photo-api}: Container photo-api failed liveness probe, will be restarted
```

## After fixes

```text
Name:             photo-api-6df6744c5-rv2nx
Namespace:        haven
Priority:         0
Service Account:  photo-api
Node:             haven-control-plane/172.18.0.2
Start Time:       Mon, 14 Dec 2026 00:58:00 +0530
Labels:           app=photo-api
                  pod-template-hash=6df6744c5
Annotations:      <none>
Status:           Running
IP:               10.244.0.6
IPs:
  IP:           10.244.0.6
Controlled By:  ReplicaSet/photo-api-6df6744c5
Containers:
  photo-api:
    Container ID:   containerd://57859745794869d3bcf21b488c372242557ba3eb0b9b6a17dd0c977a7eb352aa
    Image:          haven/photo-api:dev
    Image ID:       sha256:e7fa0a959bbbc1288cfd790fe3c100e7ee5dbd2a25c41d970b6ee28229649785
    Port:           8080/TCP
    Host Port:      0/TCP
    State:          Running
      Started:      Mon, 14 Dec 2026 00:58:00 +0530
    Ready:          True
    Restart Count:  0
    Liveness:       http-get http://:8080/healthz delay=5s timeout=1s period=5s #success=1 #failure=3
    Readiness:      http-get http://:8080/ready delay=0s timeout=1s period=5s #success=1 #failure=3
    Environment:    <none>
    Mounts:
      /var/run/secrets/kubernetes.io/serviceaccount from kube-api-access-5thgm (ro)
Conditions:
  Type                        Status
  PodReadyToStartContainers   True 
  Initialized                 True 
  Ready                       True 
  ContainersReady             True 
  PodScheduled                True 
Volumes:
  kube-api-access-5thgm:
    Type:                    Projected (a volume that contains injected data from multiple sources)
    TokenExpirationSeconds:  3607
    ConfigMapName:           kube-root-ca.crt
    Optional:                false
    DownwardAPI:             true
QoS Class:                   BestEffort
Node-Selectors:              <none>
Tolerations:                 node.kubernetes.io/not-ready:NoExecute op=Exists for 300s
                             node.kubernetes.io/unreachable:NoExecute op=Exists for 300s
```

### Service verification (`port-forward` + `curl`)

```text
$ kubectl -n haven get pods
NAME                         READY   STATUS    RESTARTS   AGE
photo-api-6df6744c5-rv2nx    1/1     Running   0          2s

$ curl -fsS http://127.0.0.1:18080/
{"service": "photo-api", "config": {"max_upload_mb": "25", "region": "us-east-1"}}
```

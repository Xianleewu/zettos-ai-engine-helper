# 开启局域网监听(并安全地暴露)

引擎默认 `bind: 127.0.0.1`,只能在设备本机访问。要从局域网其它机器调用,需要让它监听
内网地址 —— 但**引擎 API 没有鉴权**,裸暴露有风险,务必配合下面的安全加固。

## 改法

1. SSH 进设备,找到已安装的配置文件(通常名为 `zettos-ai-engine-config.json`,
   具体路径以你的设备部署为准 —— 用 `find / -name 'zettos-ai-engine-config.json' 2>/dev/null` 定位)。

2. 修改 `server` 段:

   ```json
   "server": {
       "port": 5000,
       "bind": "192.168.x.x",     // 改成设备的内网网卡 IP(优先),或 "0.0.0.0"(所有网卡)
       "threads": 4,
       "workers": 1,
       "max_inflight": 32
   }
   ```

3. 重启引擎服务(以你设备的服务管理方式为准,如 systemd:`systemctl restart <engine-service>`)。

4. 在另一台局域网机器验证:

   ```bash
   curl -s http://<DEVICE_IP>:5000/zettos/aisdk/ping
   # 期望: {"status":"pong","timestamp":...}
   ```

## 安全加固(必读)

引擎 API **无鉴权**,任何能访问到端口的人都能调用你的模型、读你提供路径的文件。

- ✅ **优先绑指定内网网卡 IP**,而不是 `0.0.0.0`,缩小暴露面。
- ✅ **防火墙限制来源**:只放行可信网段,例如
  ```bash
  iptables -A INPUT -p tcp --dport 5000 -s 192.168.x.0/24 -j ACCEPT
  iptables -A INPUT -p tcp --dport 5000 -j DROP
  ```
- ✅ **远程访问优先 SSH 隧道**(引擎仍只听本机,最安全):
  ```bash
  ssh -fN -L 15000:127.0.0.1:5000 <user>@<DEVICE_IP>
  export ZETTOS_AI_BASE_URL=http://127.0.0.1:15000
  ```
- ✅ **需要鉴权/限流**:在引擎前面挂一个带 token 的反向代理(nginx / Caddy),引擎只听 `127.0.0.1`,
  代理对外并校验 `Authorization`。本仓库不内置代理,只给思路。
- ❌ **绝不**把 5000 端口转发到公网 / 暴露到互联网。
- ⚠️ 实测完记得把临时放开的监听或隧道关掉。

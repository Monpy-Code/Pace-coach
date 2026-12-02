// 이 컨테이너에는 uid 1000 의 passwd 엔트리가 없어 os.userInfo() 가 ENOENT 로 던진다.
// Capacitor CLI(@ionic/utils-terminal)가 시작 시 os.userInfo() 를 부르므로,
// node_modules 는 건드리지 않고 NODE_OPTIONS=--require 로 이 shim 만 미리 물린다.
const os = require("os");
const orig = os.userInfo;

os.userInfo = function userInfo(options) {
  try {
    return orig.call(os, options);
  } catch (e) {
    const fallback = {
      uid: 1000,
      gid: 1000,
      username: process.env.USER || "builder",
      homedir: process.env.HOME || "/workspace",
      shell: "/bin/sh",
    };
    return options && options.encoding === "buffer" ? Buffer.from(JSON.stringify(fallback)) : fallback;
  }
};

import axios from 'axios'
import qs from 'qs'

function errorHandle(status, other) {
  switch (status) {
    case 400:
      console.log("信息校验失败");
      break;
    case 401:
      console.log("服务器认证失败");
      break;
    case 403:
      console.log("服务器拒绝访问");
      break;
    case 404:
      console.log("请求资源不存在");
      break;
    case 502:
      console.log("服务器错误");
      break;
    default:
      console.log(other);
      break;
  }
}
axios.interceptors.request.use(
  config => {
    if (config.method === "post") {
      let lidongyuan = false;
      if (lidongyuan) {
        config.url = config.url + '/';
      }
    }
    return config;
  },
  error => Promise.reject(error)
);
axios.interceptors.response.use(
  response => {
    return response.status === 200 ? Promise.resolve(response) : Promise.reject(response)
  },
  error => {
    const { response } = error;
    console.log(error);
    errorHandle(response.status, response.info);
  });

export default axios;
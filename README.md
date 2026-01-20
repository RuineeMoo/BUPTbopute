# 启动流程

### 1、启动后端

1.1 记住自己的数据库连接的账户和密码，并在backend_py/controller.py中更改DATABASE_USER_NAME和DATABASE_USER_PASSWORD。

1.2 创建一个空数据库backend。（也可更改为其他名字，但需在代码中进行相应更改）

1.3 在backend_py/sever.py中将host更改为自己的IP地址。

1.4 启动server。

```cmd
cd backend_py
python server.py
```

### 2、启动前端

2.1 在frontend/vite.config.js中将target更改为自己的IP地址。

2.2 启动前端程序。

```cmd
cd frontend
npm install
npm run dev
```

**完成以上两步可在页面中进行操作，若要完成后端自动读取测试用例的功能，请完成第三步。**

### 3、启动测试

```cmd
cd tests
python TEST.py
```


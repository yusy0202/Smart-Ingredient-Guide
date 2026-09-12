# ===== 前端 Dockerfile =====
# 多阶段构建：先构建 React 应用，再使用 nginx 提供静态服务

# ===== 阶段一：构建阶段 =====
FROM node:20-alpine AS builder

# 设置工作目录
WORKDIR /app

# 设置环境变量（加快构建速度）
ENV CI=false \
    GENERATE_SOURCEMAP=false

# 先复制依赖文件，利用 Docker 缓存层加速构建
COPY package*.json ./

# 安装依赖
RUN npm install

# 复制项目源码
COPY . .

# 构建 React 生产环境产物
RUN npm run build

# ===== 阶段二：运行阶段 =====
FROM nginx:alpine

# 设置时区
ENV TZ=Asia/Shanghai
RUN apk add --no-cache tzdata \
    && cp /usr/share/zoneinfo/Asia/Shanghai /etc/localtime \
    && echo "Asia/Shanghai" > /etc/timezone

# 复制自定义 nginx 配置文件
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 从构建阶段复制打包产物到 nginx 静态目录
COPY --from=builder /app/dist /usr/share/nginx/html

# 暴露 80 端口
EXPOSE 80

# 启动 nginx
CMD ["nginx", "-g", "daemon off;"]

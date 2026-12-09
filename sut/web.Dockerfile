# Front-end do SUT: React (react-scripts 3.3.0), build de produção servido por nginx.
# Node 16 porque o webpack 4 do react-scripts 3.x não compila em Node 17+ sem flags extras.
FROM node:16-bullseye AS build
ARG SUT_REPO=https://github.com/CodAffection/React-CRUD-with-Asp.Net-Core-Web-API.git
ARG SUT_COMMIT=c18f2956e937597019eebe4251776c8c22c47bac
RUN git clone "$SUT_REPO" /src && cd /src && git checkout "$SUT_COMMIT"
WORKDIR /src/react-app
RUN npm install --no-audit --no-fund && npm run build

FROM nginx:1.27-alpine
COPY --from=build /src/react-app/build /usr/share/nginx/html
EXPOSE 80

# Back-end do SUT: ASP.NET Core Web API (netcoreapp3.0), compilado a partir do commit fixado.
ARG SDK_IMAGE=mcr.microsoft.com/dotnet/core/sdk:3.0
ARG RUNTIME_IMAGE=mcr.microsoft.com/dotnet/core/aspnet:3.0

FROM ${SDK_IMAGE} AS build
ARG SUT_REPO=https://github.com/CodAffection/React-CRUD-with-Asp.Net-Core-Web-API.git
ARG SUT_COMMIT=c18f2956e937597019eebe4251776c8c22c47bac
RUN git clone "$SUT_REPO" /src && cd /src && git checkout "$SUT_COMMIT"
WORKDIR /src/WebAPI/WebAPI
RUN dotnet publish WebAPI.csproj -c Release -o /app

FROM ${RUNTIME_IMAGE}
WORKDIR /app
COPY --from=build /app .
ENV ASPNETCORE_URLS=http://+:60671
EXPOSE 60671
ENTRYPOINT ["dotnet", "WebAPI.dll"]

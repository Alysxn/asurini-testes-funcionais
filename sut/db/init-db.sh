#!/bin/bash
# Executa init.sql no SQL Server do serviço "db". Funciona com mssql-tools18 ou mssql-tools.
set -e
if [ -x /opt/mssql-tools18/bin/sqlcmd ]; then
  SQLCMD="/opt/mssql-tools18/bin/sqlcmd -C"
else
  SQLCMD="/opt/mssql-tools/bin/sqlcmd"
fi
for i in $(seq 1 30); do
  if $SQLCMD -b -S db -U sa -P "$MSSQL_SA_PASSWORD" -i /init/init.sql; then
    echo "Banco DonationDB pronto."
    exit 0
  fi
  echo "SQL Server ainda não aceita conexões (tentativa $i/30)..."
  sleep 2
done
echo "Falha ao inicializar o banco." >&2
exit 1

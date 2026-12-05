# Recuperação Vercel — 05/12/2026

Backup parcial, não autorização de exclusão. 8/38 blobs com SHA-1 idêntico ao UID original. Todos os 12 inventários estão no manifesto. Execute `python restore.py` para auditoria; `python restore.py --deployment ID --output nova-pasta` para reconstruir somente um deployment integral. A configuração original da Vercel, inclusive redirecionamento, é arquivada, não aplicada. Nenhuma alteração em produção. Branch de auditoria separada da main.

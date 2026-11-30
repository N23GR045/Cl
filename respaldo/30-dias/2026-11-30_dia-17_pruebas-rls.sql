-- Datos ficticios: Ana (a...1) y Beto (b...2) en "Piso"; Carla (c...3) fuera.
insert into grupos(id,nombre,creado_por) values ('11111111-1111-1111-1111-111111111111','Piso (ficticio)','aaaaaaaa-0000-0000-0000-000000000001');
insert into miembros values ('11111111-1111-1111-1111-111111111111','aaaaaaaa-0000-0000-0000-000000000001'),('11111111-1111-1111-1111-111111111111','bbbbbbbb-0000-0000-0000-000000000002');
insert into gastos(grupo_id,pagado_por,importe_cent,concepto,creado_por) values ('11111111-1111-1111-1111-111111111111','aaaaaaaa-0000-0000-0000-000000000001',2500,'Compra','aaaaaaaa-0000-0000-0000-000000000001');
set role authenticated;
\echo '--- P1 Beto (miembro) ve el gasto: esperado 1'
set request.jwt.claim.sub = 'bbbbbbbb-0000-0000-0000-000000000002'; select count(*) from gastos;
\echo '--- P2 Carla (ajena) ve gastos: esperado 0 (IDOR bloqueado)'
set request.jwt.claim.sub = 'cccccccc-0000-0000-0000-000000000003'; select count(*) from gastos where grupo_id='11111111-1111-1111-1111-111111111111';
\echo '--- P3 Carla mete un gasto en el grupo ajeno: esperado ERROR RLS'
insert into gastos(grupo_id,pagado_por,importe_cent,concepto) values ('11111111-1111-1111-1111-111111111111','cccccccc-0000-0000-0000-000000000003',100,'trampa');
\echo '--- P4 Beto falsifica creado_por = Ana: esperado ERROR RLS (suplantación)'
set request.jwt.claim.sub = 'bbbbbbbb-0000-0000-0000-000000000002';
insert into gastos(grupo_id,pagado_por,importe_cent,concepto,creado_por) values ('11111111-1111-1111-1111-111111111111','bbbbbbbb-0000-0000-0000-000000000002',100,'x','aaaaaaaa-0000-0000-0000-000000000001');
\echo '--- P5 importe negativo: esperado ERROR check'
insert into gastos(grupo_id,pagado_por,importe_cent,concepto) values ('11111111-1111-1111-1111-111111111111','bbbbbbbb-0000-0000-0000-000000000002',-500,'x');
\echo '--- P6 Beto mete gasto válido y lo audita: esperado INSERT 0 1'
insert into gastos(grupo_id,pagado_por,importe_cent,concepto) values ('11111111-1111-1111-1111-111111111111','bbbbbbbb-0000-0000-0000-000000000002',1200,'Luz');
\echo '--- P7 Beto intenta borrar el gasto de Ana: esperado DELETE 0'
delete from gastos where concepto='Compra';
\echo '--- P8 Beto intenta borrar su auditoría: esperado ERROR permiso'
delete from auditoria;
\echo '--- P9 Beto edita un importe (no hay UPDATE): esperado ERROR permiso'
update gastos set importe_cent=1 where concepto='Luz';
\echo '--- P10 Beto ve su auditoría: esperado 1'
select count(*) from auditoria;

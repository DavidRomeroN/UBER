from sqlalchemy import create_engine
if 'data_exporter' not in globals():
    from mage_ai.data_preparation.decorators import data_exporter


@data_exporter
def export_data_to_postgres(data, **kwargs) -> None:
    """
    Cambiamos 'replace' por 'append' para acumular los datos en la BD.
    """
    engine = create_engine('postgresql://mage_user:mage_password@uber_postgres:5432/uber_analytics')
    
    for table_name, df in data.items():
        print(f"📥 Acumulando tabla '{table_name}' ({len(df)} filas)...")
        
        # 🌟 CAMBIO CLAVE: 'append' en lugar de 'replace'
        df.to_sql(
            name=table_name,
            con=engine,
            if_exists='append', 
            index=False,
            chunksize=10000
        )
        print(f"✅ Tabla '{table_name}' acumulada.")
        
    print("✨ ¡ETL COMPLETADO! Los datos de abril se sumaron a los anteriores.")
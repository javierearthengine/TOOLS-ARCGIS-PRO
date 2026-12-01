# -*- coding: utf-8 -*-
# By Javier Montes

"""
Clean Raster I9 - Limpieza de pixeles aislados en un raster clasificado.

Generado originalmente con ArcGIS ModelBuilder (2026-12-01) y adaptado para
que no dependa de rutas locales:
  - Los rasteres intermedios se guardan en la scratch GDB del usuario.
  - La salida la define quien ejecuta la herramienta. Si no se indica, se
    guarda en el espacio de trabajo actual (en ArcGIS Pro, la geodatabase
    predeterminada del proyecto).

Uso desde la linea de comandos (Python de ArcGIS Pro):
    python CleanRaster_I9 <raster_entrada> [pixeles_minimos] [vecinos] [agrupacion] [valor_fondo] [raster_salida]
"""
import os
import arcpy
from arcpy.ia import *
from arcpy.sa import *
from sys import argv

#For inline variable substitution, parameters passed as a String are evaluated using locals(), globals() and isinstance(). To override, substitute values directly.
def LimpiezaPixeles11(Input_Raster, Pixeles_minimos=5, Number_of_neighbors_to_use="EIGHT", Zone_grouping_method="WITHIN", Valor_fondo=99, Raster_de_salida=None):  # Clean Raster I9

    # Salida por defecto: espacio de trabajo actual o, si no hay, la scratch GDB.
    if not Raster_de_salida:
        destino = arcpy.env.workspace or arcpy.env.scratchGDB
        nombre = "raster_limpio" if destino.lower().endswith(".gdb") else "raster_limpio.tif"
        Raster_de_salida = os.path.join(destino, nombre)

    # To allow overwriting outputs change overwriteOutput option to True.
    arcpy.env.overwriteOutput = False

    # Check out any necessary licenses.
    arcpy.CheckOutExtension("3D")
    arcpy.CheckOutExtension("spatial")
    arcpy.CheckOutExtension("ImageAnalyst")

    Input_false_raster_or_constant_value = 1

    # Process: Is Null (IsNull) (sa)
    esnulo = fr"{arcpy.env.scratchGDB}\esnulo"
    Is_Null = esnulo
    esnulo = arcpy.sa.IsNull(Input_Raster.__str__().format(**locals(),**globals())if isinstance(Input_Raster, str) else Input_Raster)
    esnulo.save(Is_Null)

    # Process: Con (Con) (sa)
    relleno = fr"{arcpy.env.scratchGDB}\relleno"
    Con = relleno
    relleno = arcpy.sa.Con(esnulo, Valor_fondo.__str__().format(**locals(),**globals())if isinstance(Valor_fondo, str) else Valor_fondo, Input_Raster.__str__().format(**locals(),**globals())if isinstance(Input_Raster, str) else Input_Raster, "")
    relleno.save(Con)

    # Process: Region Group (RegionGroup) (sa)
    Output_Raster_Region_Group = fr"{arcpy.env.scratchGDB}\regiones"
    Region_Group = Output_Raster_Region_Group
    Output_Raster_Region_Group = arcpy.sa.RegionGroup(relleno, Number_of_neighbors_to_use.__str__().format(**locals(),**globals())if isinstance(Number_of_neighbors_to_use, str) else Number_of_neighbors_to_use, Zone_grouping_method.__str__().format(**locals(),**globals())if isinstance(Zone_grouping_method, str) else Zone_grouping_method, "NO_LINK", None)
    Output_Raster_Region_Group.save(Region_Group)

    # Process: Set Null (SetNull) (ia)
    Output_Raster_Set_Null = fr"{arcpy.env.scratchGDB}\mascara"
    Set_Null = Output_Raster_Set_Null
    if int(Pixeles_minimos):
        Output_Raster_Set_Null = arcpy.ia.SetNull(Output_Raster_Region_Group, Input_false_raster_or_constant_value, f"Count < {Pixeles_minimos}")
        Output_Raster_Set_Null.save(Set_Null)

    # Process: Nibble (Nibble) (sa)
    Output_Raster_Nibble = fr"{arcpy.env.scratchGDB}\nibble"
    Nibble = Output_Raster_Nibble
    if int(Pixeles_minimos):
        Output_Raster_Nibble = arcpy.sa.Nibble(relleno, Output_Raster_Set_Null, "DATA_ONLY", "PRESERVE_NODATA", "")
        Output_Raster_Nibble.save(Nibble)

    # Process: Set Null (2) (SetNull) (ia)
    Set_Null_2_ = Raster_de_salida
    if int(Pixeles_minimos) and int(Valor_fondo):
        Raster_de_salida = arcpy.ia.SetNull(Output_Raster_Nibble, Output_Raster_Nibble, f"Value = {Valor_fondo}")
        Raster_de_salida.save(Set_Null_2_)

if __name__ == '__main__':
    LimpiezaPixeles11(*argv[1:])

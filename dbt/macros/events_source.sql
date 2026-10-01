{#- Cleaned events: parquet produced by the ETL, or a CSV fixture for tests. -#}
{% macro events_source() -%}
    {%- set path = var('events_path') -%}
    {%- if path.endswith('.csv') -%}
        read_csv_auto('{{ path }}', header = true)
    {%- else -%}
        read_parquet('{{ path }}')
    {%- endif -%}
{%- endmacro %}

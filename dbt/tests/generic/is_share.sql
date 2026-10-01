{% test is_share(model, column_name) %}
-- A rate must stay within [0, 1]; NULL is allowed when the denominator is 0.
select {{ column_name }}
from {{ model }}
where {{ column_name }} < 0 or {{ column_name }} > 1
{% endtest %}

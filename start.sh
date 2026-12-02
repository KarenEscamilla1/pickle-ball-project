python manage.py collectstatic --noinput
python manage.py migrate


gunicorn pik_tour.wsgi:application 

''' notes 
1. set virutal env:
    py -3 -m venv [virtual env name]
    django_venv/scripts/activate
    pip insall django
2. create django project
    django-admin startproject [project name] .
    #if it doesn't work bc its a work laptop then do python -m django startproject [project name] .
    #don't forget the "."
3. create the data base
    py manage.py migrate
4 to view project:
    py manage.py runserver
    # to stop running server do CTRL + C
5. Create debugger launch profile 
    go to run and debug and click on create a launch.json file 
    ### add this to launch.json file
            "name": "Python: Django",
            "type": "debugpy",
            "request": "launch",
            "program": "${file}",
            "console": "integratedTerminal",
            "args": [
                "runserver",
                "--noreload"
            ],
            "django": true,
6. Start an app:
    py manage.py startapp MainApp
    *activate the model by adding 'MainApp' into installed apps

    
    '''
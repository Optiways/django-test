# Django technical test / Backend (English version first, French version below)

## Technical stack

| Name | Version |
| ------ | ------- |
| Python | 3.9 |
| Django | 4.2.16 |

- This project was created using Python 3.7. You are free to use another version, but this is the one we recommend.  
recommended.
- The database is freely selectable. The project is configured to use `sqlite` by default.

/ ! \ To keep the `ipython==8.29.0` requirement, a minimum Python version of `3.10` is required; it can be removed if necessary, as it is not used in the project.

### Start the project

All Makefile commands are accessible with

```bash
make help
```

*From your Python virtualenv*:

```bash
make install
make migrate
make run
```

Scripts are available to help you quickly create data and take control of the project and are available via Makefile targets.  
in hand:

- `create_data`
- `create_buses`
- `create_drivers`
- `create_places`
- `create_users`
- `create_bus_shifts`

For example:

```bash
make create_test_data
make create_test_data/drivers N=5
```




# Test technique Django / Backend

## Stack Technique

| Nom    | Version |
| ------ | ------- |
| Python | 3.9     |
| Django | 4.2.16  |

- Le projet à été réalisé en utilisant Python 3.7. Vous êtes libre d'utiliser une autre version mais c'est celle que  
nous vous conseillons.
- La base de donnée est au choix. Le projet est configuré pour utiliser `sqlite` par défaut.

/ ! \ Pour conserver le requirement `ipython==8.29.0` il est nécessaire d'utiliser une version minimum `3.10` de Python, il est possible de le retirer si besoin car il n'est pas utilisé dans le projet.

### Démarrer le projet

L'ensemble des commandes du Makefile sont accessibles avec

```bash
make help
```

*Depuis votre virtualenv Python*:

```bash
make install
make migrate
make run
```

Des scripts sont à votre disposition pour vous permettre de rapidement créer de la donnée et de prendre le projet en  
main et sont disponibles via des targets du Makefile:

- `create_data`
- `create_buses`
- `create_drivers`
- `create_places`
- `create_users`
- `create_bus_shifts`

Par exemple:

```bash
make create_test_data
make create_test_data/drivers N=5
```

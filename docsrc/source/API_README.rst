.. role:: raw-html-m2r(raw)
   :format: html


OSXPhotos Python API
====================

In addition to a command line interface, OSXPhotos provides a access to a Python API that allows you to easily access a Photos library, often with just a few lines of code.

Table of Contents
-----------------


* `Example uses of the Python package <#example-uses-of-the-python-package>`_
* `Building simple command line tools <#building-simple-command-line-tools>`_
* `Concurrency <#concurrency>`_
* `Calling CLI commands from Python <#calling-cli-commands-from-python>`_
* `Package Interface <#package-interface>`_

  * `PhotosDB <#photosdb>`_
  * `QueryOptions <#queryoptions>`_
  * `PhotoInfo <#photoinfo>`_
  * `ExifInfo <#exifinfo>`_
  * `AlbumInfo <#albuminfo>`_
  * `ImportInfo <#importinfo>`_
  * `ProjectInfo <#projectinfo>`_
  * `MomentInfo <#momentinfo>`_
  * `FolderInfo <#folderinfo>`_
  * `PlaceInfo <#placeinfo>`_
  * `ScoreInfo <#scoreinfo>`_
  * `SearchInfo <#searchinfo>`_
  * `PersonInfo <#personinfo>`_
  * `FaceInfo <#faceinfo>`_
  * `CommentInfo <#commentinfo>`_
  * `LikeInfo <#likeinfo>`_
  * `AdjustmentsInfo <#adjustmentsinfo>`_
  * `PhotoTables <#phototables>`_
  * `Raw Photos <#raw-photos>`_
  * `Template System <#template-system>`_
  * `ExifTool <#exiftool>`_
  * `PhotoExporter <#photoexporter>`_
  * `ExifWriter <#exifwriter>`_
  * `SidecarWriter <#sidecarwriter>`_
  * `PhotosAlbum <#photosalbum>`_
  * `Text Detection <#textdetection>`_
  * `Compare Libraries <#comparelibraries>`_
  * `Utility Functions <#utility-functions>`_

* `Additional Examples <#additional-examples>`_

:raw-html-m2r:`<a name="example-uses-of-the-python-package">Example uses of the Python package</a>`
-------------------------------------------------------------------------------------------------------

Print filename, date created, title, and keywords for all photos in a library
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: python

   """print filename, date created, title, and keywords for all photos in Photos library"""

   import osxphotos

   if __name__ == "__main__":
       photosdb = osxphotos.PhotosDB()
       for photo in photosdb.photos():
           print(photo.original_filename, photo.date, photo.title, photo.keywords)

The primary interface to the Photos library is the `PhotosDB <#photosdb>`__ object.  The `PhotosDB <#photosdb>`__ object provides access to the photos in the library via the `photos <#photosdbphotos>`__ method and the `query <#photosdbquery>`__.  These methods returns a list of `PhotoInfo <#photoinfo>`__ objects, one for each photo in the library.  The `PhotoInfo <#photoinfo>`__ object provides access to the metadata for each photo.

:raw-html-m2r:`<a name="building-simple-command-line-tools">Building simple command line tools</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

osxphotos provides several useful helper functions to make it easy to build simple command line tools.  For example, the following code will print information about all photos in a library or a subset of photos filtered by one or more query options.  This mirrors the ``osxphotos query`` command line tool. Tools built using these helper functions can be easily distributed as a single file and run via ``osxphotos run script.py`` so the user doesn't need to install python, any dependencies, or create a virtual environment.

Here's a simple example showing how to use the ``query_command`` decorator to implement a simple command line tool. The ``query_command`` decorator turns your function into a full-fledged `Click <https://palletsprojects.com/p/click/>`__ command line app that can be run via ``osxphotos run example.py`` or ``python example.py`` if you have pip installed osxphotos.  Your command will include all the query options available in ``osxphotos query`` as command line options as well as ``--verbose`` and other convenient options.


.. raw:: html

   <!--[[[cog
   cog.out("\n```python\n")
   with open("examples/cli_example_1.py", "r") as f:
       cog.out(f.read())
   cog.out("```\n")
   ]]]-->



.. code-block:: python

   """Sample query command for osxphotos

   This shows how simple it is to create a command line tool using osxphotos to process your photos.

   Using the @query_command decorator turns your function to a full-fledged command line app that
   can be run via `osxphotos run cli_example_1.py` or `python cli_example_1.py` if you have pip installed osxphotos.

   Using this decorator makes it very easy to create a quick command line tool that can operate on
   a subset of your photos. Additionally, writing a command in this way makes it easy to later
   incorporate the command into osxphotos as a full-fledged command.

   The decorator will add all the query options available in `osxphotos query` as command line options
   as well as the following options:
   --verbose
   --timestamp
   --theme
   --db
   --debug (hidden, won't show in help)

   The decorated function will perform the query and pass the list of filtered PhotoInfo objects
   to your function.  You can then do whatever you want with the photos.

   For example, to run the command on only selected photos:

       osxphotos run cli_example_1.py --selected

   To run the command on all photos with the keyword "foo":

       osxphotos run cli_example_1.py --keyword foo

   For more advanced example, see `cli_example_2.py`
   """

   from __future__ import annotations

   import osxphotos
   from osxphotos.cli import query_command, verbose


   @query_command
   def example(photos: list[osxphotos.PhotoInfo], **kwargs):
       """Sample query command for osxphotos. Prints out the filename and date of each photo.

       Whatever text you put in the function's docstring here, will be used as the command's
       help text when run via `osxphotos run cli_example_1.py --help` or `python cli_example_1.py --help`
       """

       # verbose() will print to stdout if --verbose option is set
       # you can optionally provide a level (default is 1) to print only if --verbose is set to that level
       # for example: -VV or --verbose --verbose == level 2
       verbose(f"Found {len(photos)} photo(s)")
       verbose("This message will only be printed if verbose level 2 is set", level=2)

       # do something with photos here
       for photo in photos:
           # photos is a list of PhotoInfo objects
           # see: https://rhettbull.github.io/osxphotos/reference.html#osxphotos.PhotoInfo
           verbose(f"Processing {photo.original_filename}")
           print(f"{photo.original_filename} {photo.date}")


   if __name__ == "__main__":
       # call your function here
       # you do not need to pass any arguments to the function
       # as the decorator will handle parsing the command line arguments
       example()


.. raw:: html

   <!--[[[end]]]-->



Here is a more advanced example that shows how to implement a script with a "dry run" and "resume" capability that preserves state between runs. Using the built-in helpers allows you to implement complex behavior in just a few lines of code.


.. raw:: html

   <!--[[[cog
   cog.out("\n```python\n")
   with open("examples/cli_example_2.py", "r") as f:
       cog.out(f.read())
   cog.out("```\n")
   ]]]-->



.. code-block:: python

   """Sample query command for osxphotos

   This shows how simple it is to create a command line tool using osxphotos to process your photos.

   Using the @query_command decorator turns your function to a full-fledged command line app that
   can be run via `osxphotos run cli_example_2.py` or `python cli_example_2.py` if you have pip installed osxphotos.

   Using this decorator makes it very easy to create a quick command line tool that can operate on
   a subset of your photos. Additionally, writing a command in this way makes it easy to later
   incorporate the command into osxphotos as a full-fledged command.

   The decorator will add all the query options available in `osxphotos query` as command line options
   as well as the following options:
   --verbose
   --timestamp
   --theme
   --db
   --debug (hidden, won't show in help)

   The decorated function will perform the query and pass the list of filtered PhotoInfo objects
   to your function.  You can then do whatever you want with the photos.

   For example, to run the command on only selected photos:

       osxphotos run cli_example_2.py --selected

   To run the command on all photos with the keyword "foo":

       osxphotos run cli_example_2.py --keyword foo

   The following helper functions may be useful and can be imported from osxphotos.cli:

       abort(message: str, exit_code: int = 1)
           Abort with error message and exit code
       echo(message: str)
           Print message to stdout using rich formatting
       echo_error(message: str)
           Print message to stderr using rich formatting
       logger: logging.Logger
           Python logger for osxphotos; for example, logger.debug("debug message")
       verbose(*args, level: int = 1)
           Print args to stdout if --verbose option is set
       query_command: decorator to create an osxphotos query command
       kvstore(name: str) -> SQLiteKVStore useful for storing state between runs

   The verbose, echo, and echo_error functions use rich formatting to print messages to stdout and stderr.
   See https://github.com/Textualize/rich for more information on rich formatting.

   In addition to standard rich formatting styles, the following styles will be defined
   (and can be changed using --theme):

       [change]: something change
       [no_change]: indicate no change
       [count]: a count
       [error]: an error
       [filename]: a filename
       [filepath]: a filepath
       [num]: a number
       [time]: a time or date
       [tz]: a timezone
       [warning]: a warning
       [uuid]: a uuid

   The tags should be closed with [/] to end the style.  For example:

       echo("[filename]foo[/] [time]bar[/]")

   For simpler examples, see `cli_example_1.py`
   """

   from __future__ import annotations

   import datetime

   import click

   import osxphotos
   from osxphotos.cli import (
       abort,
       echo,
       echo_error,
       kvstore,
       logger,
       query_command,
       verbose,
   )


   @query_command()
   @click.option(
       "--resume",
       is_flag=True,
       help="Resume processing from last run, do not reprocess photos",
   )
   @click.option(
       "--dry-run", is_flag=True, help="Do a dry run, don't actually do anything"
   )
   def example(resume, dry_run, photos: list[osxphotos.PhotoInfo], **kwargs):
       """Sample query command for osxphotos. Prints out the filename and date of each photo.

       Whatever text you put in the function's docstring here, will be used as the command's
       help text when run via `osxphotos run cli_example_2.py --help` or `python cli_example_2.py --help`

       The @query_command decorator returns a click.command so you can add additional options
       using standard click decorators.  For example, the --resume and --dry-run options.
       For more information on click, see https://palletsprojects.com/p/click/.
       """

       # abort will print the message to stderr and exit with the given exit code
       if not photos:
           abort("Nothing to do!", 1)

       # verbose() will print to stdout if --verbose option is set
       # you can optionally provide a level (default is 1) to print only if --verbose is set to that level
       # for example: -VV or --verbose --verbose == level 2
       verbose(f"Found [count]{len(photos)}[/] photos")
       verbose("This message will only be printed if verbose level 2 is set", level=2)

       # the logger is a python logging.Logger object
       # debug messages will only be printed if --debug option is set
       logger.debug(f"{kwargs=}")

       # kvstore() returns a SQLiteKVStore object for storing state between runs
       # this is basically a persistent dictionary that can be used to store state
       # see https://github.com/RhetTbull/sqlitekvstore for more information
       kv = kvstore("cli_example_2")
       verbose(f"Using key-value cache: {kv.path}")

       # do something with photos here
       for photo in photos:
           # photos is a list of PhotoInfo objects
           # see: https://rhettbull.github.io/osxphotos/reference.html#osxphotos.PhotoInfo
           if resume and photo.uuid in kv:
               echo(
                   f"Skipping processed photo [filename]{photo.original_filename}[/] ([uuid]{photo.uuid}[/])"
               )
               continue

           # store the uuid and current time in the kvstore
           # the key and value must be a type supported by SQLite: int, float, str, bytes, bool, None
           # if you need to store other values, you should serialize them to a string or bytes first
           # for example, using json.dumps() or pickle.dumps()
           kv[photo.uuid] = datetime.datetime.now().isoformat()
           echo(f"Processing [filename]{photo.original_filename}[/] [time]{photo.date}[/]")
           if not dry_run:
               # do something with the photo here
               echo(f"Doing something with [filename]{photo.original_filename}[/]")

       # echo_error will print to stderr
       # if you add [warning] or [error], it will be formatted accordingly
       # and include an emoji to make the message stand out
       echo_error("[warning]This is a warning message!")
       echo_error("[error]This is an error message!")


   if __name__ == "__main__":
       # call your function here
       # you do not need to pass any arguments to the function
       # as the decorator will handle parsing the command line arguments
       example()


.. raw:: html

   <!--[[[end]]]-->



In addition to the ``query_command`` decorator, you can also use the ``selection_command`` decorator to implement a command that operates on the current selection in Photos.


.. raw:: html

   <!--[[[cog
   cog.out("\n```python\n")
   with open("examples/cli_example_3.py", "r") as f:
       cog.out(f.read())
   cog.out("```\n")
   ]]]-->



.. code-block:: python

   """Sample query command for osxphotos

   This shows how simple it is to create a command line tool using osxphotos to process your photos.

   Using the @selection_command decorator turns your function to a full-fledged command line app that
   can be run via `osxphotos run cli_example_1.py` or `python cli_example_1.py` if you have pip installed osxphotos.

   Using this decorator makes it very easy to create a quick command line tool that can operate on
   a subset of your photos. Additionally, writing a command in this way makes it easy to later
   incorporate the command into osxphotos as a full-fledged command.

   The decorator will add the following options to your command:
   --verbose
   --timestamp
   --theme
   --db
   --debug (hidden, won't show in help)

   The decorated function will get the selected photos and pass the list of PhotoInfo objects
   to your function.  You can then do whatever you want with the photos.
   """

   from __future__ import annotations

   import osxphotos
   from osxphotos.cli import selection_command, verbose


   @selection_command
   def example(photos: list[osxphotos.PhotoInfo], **kwargs):
       """Sample command for osxphotos. Prints out the filename and date of each photo
       currently selected in Photos.app.

       Whatever text you put in the function's docstring here, will be used as the command's
       help text when run via `osxphotos run cli_example_1.py --help` or `python cli_example_1.py --help`
       """

       # verbose() will print to stdout if --verbose option is set
       # you can optionally provide a level (default is 1) to print only if --verbose is set to that level
       # for example: -VV or --verbose --verbose == level 2
       verbose(f"Found {len(photos)} photo(s)")
       verbose("This message will only be printed if verbose level 2 is set", level=2)

       # do something with photos here
       for photo in photos:
           # photos is a list of PhotoInfo objects
           # see: https://rhettbull.github.io/osxphotos/reference.html#osxphotos.PhotoInfo
           verbose(f"Processing {photo.original_filename}")
           print(f"{photo.original_filename} {photo.date}")


   if __name__ == "__main__":
       # call your function here
       # you do not need to pass any arguments to the function
       # as the decorator will handle parsing the command line arguments
       example()


.. raw:: html

   <!--[[[end]]]-->



:raw-html-m2r:`<a name="concurrency">Concurrency</a>`
---------------------------------------------------------

OSXPhotos is not currently compatible with multiprocessing as the ``PhotosDB`` class cannot be pickled which required
when sharing data between processes. Photos can be exported concurrently using separate threads, however, this is
only compatible with Python 3.11 and later.  See `issue #999 <https://github.com/RhetTbull/osxphotos/issues/999>`__.
The reason for this is that internally, ``PhotoExporter`` uses a sqlite ``ExportDB`` database for managing the export,
even if you don't specify an export database. (In the case where you don't specify an export database, a temporary
in-memory database is created and then discard.) The python implementation of sqlite3 is not fully thread safe on
Python < 3.11.

For example, the following code will work on Python >= 3.11. This code is available in the ``examples`` directory as
`concurrent_export.py <https://github.com/RhetTbull/osxphotos/blob/main/examples/concurrent_export.py>`__.

.. code-block:: python

   """Example for concurrent export of photos using osxphotos.PhotoExporter.export()

   Note: concurrent export can only be used on Python 3.11 and later due to the way
   python's sqlite3 module is implemented. See https://docs.python.org/3/library/sqlite3.html#sqlite3.threadsafety
   for more information.
   """

   import concurrent.futures
   import os
   import time

   import click

   import osxphotos
   from osxphotos.cli import echo, query_command, verbose


   @query_command()
   @click.option(
       "--workers",
       metavar="WORKERS",
       help="Maximum number of worker threads to use for export. "
       "If not specified, it will default to the number of processors on the machine, multiplied by 5.",
       type=int,
   )
   @click.argument(
       "export_dir",
       type=click.Path(exists=True, file_okay=False, dir_okay=True, writable=True),
   )
   def export(workers, export_dir, photos: list[osxphotos.PhotoInfo], **kwargs):
       """Export photos"""
       workers = workers or os.cpu_count() * 5
       echo(f"Exporting {len(photos)} photos to {export_dir} using {workers} workers")
       start_t = time.perf_counter()
       with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
           futures = [
               executor.submit(p.export, export_dir, f"{p.uuid}_{p.original_filename}")
               for p in photos
           ]
           exported = []
           for future in concurrent.futures.as_completed(futures):
               exported.extend(future.result())
       end_t = time.perf_counter()
       echo(
           f"Exported {len(exported)} photos to {export_dir} in {end_t - start_t:.4f} seconds"
       )


   if __name__ == "__main__":
       export()

:raw-html-m2r:`<a name="calling-cli-commands-from-python">Calling CLI commands from Python</a>`
---------------------------------------------------------------------------------------------------

The ``osxphotos.cli`` module contains the code for the ``osxphotos`` command line tool. If you want to call the ``osxphotos export`` command from within your own code, you can do so by calling ``export_cli()``\ :

.. code-block:: pycon

   >>> from osxphotos.cli.export import export_cli
   >>> export_cli(dest="/private/tmp", update=True)

The ``export_cli()`` function takes the same arguments as the ``osxphotos export`` command. See ``osxphotos help export`` for more information. You can also reference the implementation `here <https://github.com/RhetTbull/osxphotos/blob/f4574a1158e9fbd29c906196a46d57b5dd3f322b/osxphotos/cli/export.py#L1102C16-L1292>`__.

:raw-html-m2r:`<a name="package-interface">Package Interface</a>`
---------------------------------------------------------------------

:raw-html-m2r:`<a name="photosdb">PhotosDB</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Read a Photos library database
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   osxphotos.PhotosDB()
   osxphotos.PhotosDB(path)
   osxphotos.PhotosDB(dbfile=path)

Reads the Photos library database and returns a PhotosDB object.

Pass the path to a Photos library or to a specific database file (e.g. "/Users/smith/Pictures/Photos Library.photoslibrary" or "/Users/smith/Pictures/Photos Library.photoslibrary/database/photos.db").  Normally, it's recommended you pass the path the .photoslibrary folder, not the actual database path.  **Note**\ : In Photos, users may specify a different library to open by holding down the *option* key while opening Photos.app. See also `get_last_library_path <#get-last-library-path>`__ and `get_system_library_path <#get-system-library-path>`_

If an invalid path is passed, PhotosDB will raise ``FileNotFoundError`` exception.

**Note**\ : If neither path or dbfile is passed, PhotosDB will use `get_last_library_path <#get-last-library-path>`__ to open the last opened Photos library.  This usually works but is not 100% reliable.  It can also lead to loading a different library than expected if the user has held down *option* key when opening Photos to switch libraries.  You may therefore want to explicitely pass the path to ``PhotosDB()``.

Open the default (last opened) Photos library
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The default library is the library that would open if the user opened Photos.app.

.. code-block:: python

   import osxphotos

   photosdb = osxphotos.PhotosDB(osxphotos.utils.get_last_library_path())

Open System Photos library
~~~~~~~~~~~~~~~~~~~~~~~~~~

In Photos 5 (Catalina / MacOS 10.15), you can use `\ ``get_system_library_path()`` <#get-system-library-path>`__ to get the path to the System photo library if you want to ensure PhotosDB opens the system library.  This does not work on older versions of MacOS. E.g.

.. code-block:: python

   import osxphotos

   path = osxphotos.get_system_library_path()
   photosdb = osxphotos.PhotosDB(path)

also,

.. code-block:: python

   import osxphotos

   path = osxphotos.get_system_library_path()
   photosdb = osxphotos.PhotosDB(dbfile=path)

Open a specific Photos library
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   import osxphotos

   photosdb = osxphotos.PhotosDB(
       dbfile="/Users/smith/Pictures/Test.photoslibrary/database/photos.db"
   )

or

.. code-block:: python

   import osxphotos

   photosdb = osxphotos.PhotosDB("/Users/smith/Pictures/Test.photoslibrary")

Pass the fully qualified path to the Photos library or the actual database file inside the library. The database is called photos.db and resides in the database folder in your Photos library.  If you pass only the path to the library, PhotosDB will add the database path automatically.  The option to pass the actual database path is provided so database files can be queried even if separated from the actual .photoslibrary file.

Returns a PhotosDB object.

**Note**\ : If you have a large library (e.g. many thousdands of photos), creating the PhotosDB object can take a long time (10s of seconds).  See `Implementation Notes <#implementation-notes>`__ for additional details.

:raw-html-m2r:`<a name="photosdbphotos">photos(keywords=None, uuid=None, persons=None, albums=None, images=True, movies=True, from_date=None, to_date=None, intrash=False)</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   photos = photosdb.photos([keywords=['keyword',]], [uuid=['uuid',]], [persons=['person',]], [albums=['album',]],[from_date=datetime.datetime],[to_date=datetime.datetime])

Returns a list of `PhotoInfo <#photoinfo>`__ objects.  Each PhotoInfo object represents a photo in the Photos Libary.

If called with no parameters, returns a list of every photo in the Photos library.

May be called with one or more of the following parameters to filter the list of photos returned:

.. code-block:: python

   photos = photosdb.photos(
       keywords=[],
       uuid=[],
       persons=[],
       albums=[],
       images=bool,
       movies=bool,
       from_date=datetime.datetime,
       to_date=datetime.datetime,
       intrash=bool,
   )


* ``keywords``\ : list of one or more keywords.  Returns only photos containing the keyword(s).  If more than one keyword is provided finds photos matching any of the keywords (e.g. treated as "or")
* ``uuid``\ : list of one or more uuids.  Returns only photos whos UUID matches.  **Note**\ : The UUID is the universally unique identifier that the Photos database uses to identify each photo.  You shouldn't normally need to use this but it is a way to access a specific photo if you know the UUID.  If more than more uuid is provided, returns photos that match any of the uuids (e.g. treated as "or")
* ``persons``\ : list of one or more persons. Returns only photos containing the person(s).  If more than one person provided, returns photos that match any of the persons (e.g. treated as "or")
* ``albums``\ : list of one or more album names.  Returns only photos contained in the album(s). If more than one album name is provided, returns photos contained in any of the albums (.e.g. treated as "or")
* ``images``\ : bool; if True, returns photos/images; default is True
* ``movies``\ : bool; if True, returns movies/videos; default is True
* ``from_date``\ : datetime.datetime; if provided, finds photos where creation date >= from_date; default is None
* ``to_date``\ : datetime.datetime; if provided, finds photos where creation date <= to_date; default is None
* ``intrash``\ : if True, finds only photos in the "Recently Deleted" or trash folder, if False does not find any photos in the trash; default is False

See also `get_photo() <#getphoto>`__ which is much faster for retrieving a single photo and `query <#photosdbquery>`__ which provides much more flexibility in querying the database.

If more than one of (keywords, uuid, persons, albums,from_date, to_date) is provided, they are treated as "and" criteria. E.g.

Finds all photos with (keyword = "wedding" or "birthday") and (persons = "Juan Rodriguez")

.. code-block:: python

   photos = photosdb.photos(keywords=["wedding", "birthday"], persons=["Juan Rodriguez"])

Find all photos tagged with keyword "wedding":

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   photos = photosdb.photos(keywords=["wedding"])

Find all photos of Maria Smith

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   photos = photosdb.photos(persons=["Maria Smith"])

Find all photos in album "Summer Vacation" or album "Ski Trip"

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   photos = photosdb.photos(albums=["Summer Vacation", "Ski Trip"])

Find the single photo with uuid = "osMNIO5sQFGZTbj9WrydRB"

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   photos = photosdb.photos(uuid=["osMNIO5sQFGZTbj9WrydRB"])

If you need to do more complicated searches, you can do this programmaticaly.  For example, find photos with keyword = "Kids" but not in album "Vacation 2019"

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   photos1 = photosdb.photos(albums=["Vacation 2019"])
   photos2 = photosdb.photos(keywords=["Kids"])
   photos3 = [p for p in photos2 if p not in photos1]

To get only movies:

.. code-block:: python

   movies = photosdb.photos(images=False, movies=True)

**Note** `PhotosDB.photos() <#photosdbphotos>`__ may return a different number of photos than Photos.app reports in the GUI. This is because `photos() <#photosdbphotos>`__ returns `hidden <#hidden>`__ photos, `shared <#shared>`__ photos, and for `burst <#burst>`__ photos, all selected burst images even if non-selected burst images have not been deleted. Photos only reports 1 single photo for each set of burst images until you "finalize" the burst by selecting key photos and deleting the others using the "Make a selection" option.

For example, in my library, Photos says I have 19,386 photos and 474 movies.  However, `PhotosDB.photos() <#photosdbphotos>`__ reports 25,002 photos.  The difference is due to 5,609 shared photos and 7 hidden photos.  (\ *Note* Shared photos only valid for Photos 5).  Similarly, filtering for just movies returns 625 results.  The difference between 625 and 474 reported by Photos is due to 151 shared movies.

.. code-block:: pycon

   >>> import osxphotos
   >>> photosdb = osxphotos.PhotosDB("/Users/smith/Pictures/Photos Library.photoslibrary")
   >>> photos = photosdb.photos()
   >>> len(photos)
   25002
   >>> shared = [p for p in photos if p.shared]
   >>> len(shared)
   5609
   >>> not_shared = [p for p in photos if not p.shared]
   >>> len(not_shared)
   19393
   >>> hidden = [p for p in photos if p.hidden]
   >>> len(hidden)
   7
   >>> movies = photosdb.photos(movies=True, images=False)
   >>> len(movies)
   625
   >>> shared_movies = [m for m in movies if m.shared]
   >>> len(shared_movies)
   151
   >>>

:raw-html-m2r:`<a name="getphoto">get_photo(uuid)</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a single PhotoInfo instance for photo with UUID matching ``uuid`` or None if no photo is found matching ``uuid``.  If you know the UUID of a photo, `\ ``get_photo()`` <#getphoto>`__ is much faster than `\ ``photos`` <#photosdbphotos>`__.  See also `photos() <#photosdbphotos>`__.

:raw-html-m2r:`<a name="photosdb-query">query(options: QueryOptions) -> List[PhotoInfo]:</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a list of `PhotoInfo <#photoinfo>`__ objects matching the query options. This is preferred method of querying the photos database. See `QueryOptions <#queryoptions>`__ for details on the options available.

:raw-html-m2r:`<a name="photosdb-keywords">keywords</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   keywords = photosdb.keywords

Returns a list of the keywords found in the Photos library that are associated with at least one photo.
See also `keywords_as_dict <#keywords-as-dict>`__.

:raw-html-m2r:`<a name="photosdb-albuminfo">album_info</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   albums = photosdb.album_info

Returns a list of `AlbumInfo <#albuminfo>`__ objects representing albums in the database or empty list if there are no albums.  See also `albums <#photosdb-albums>`__ and `burst_album_info <#photoinfo-burst-album-info>`__.

:raw-html-m2r:`<a name="photosdb-albums">albums</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   album_names = photosdb.albums

Returns a list of the album names found in the Photos library. See also `burst_albums <#photoinfo-burst-albums>`__.

**Note**\ : In Photos 5.0 (MacOS 10.15/Catalina), It is possible to have more than one album with the same name in Photos.  Albums with duplicate names are treated as a single album and the photos in each are combined.  For example, if you have two albums named "Wedding" and each has 2 photos, osxphotos will treat this as a single album named "Wedding" with 4 photos in it.

See also `album_info <#photosdb-albuminfo>`__.

:raw-html-m2r:`<a name="albums-shared">albums_shared</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of shared album names found in photos database (e.g. albums shared via iCloud photo sharing)

**Note**\ : *Only valid for Photos 5 / MacOS 10.15*\ ; on Photos <= 4, prints warning and returns empty list.

:raw-html-m2r:`<a name="photosdb-import-info">import_info</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a list of `ImportInfo <#importinfo>`__ objects representing the import sessions for the database.

:raw-html-m2r:`<a name="photosdb-project-info">project_info</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a list of `ProjectInfo <#projectinfo>`__ objects representing the projects/creations (cards, calendars, etc.) in the database.

:raw-html-m2r:`<a name="photosdb-moment-info">moment_info</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the  `MomentInfo <#momentinfo>`__ object for the photo or ``None`` if the photo does not have an associated moment.

:raw-html-m2r:`<a name="photosdb-folder-info">folder_info</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   folders = photosdb.folder_info

Returns a list of `FolderInfo <#folderinfo>`__ objects representing top level folders in the database or empty list if there are no folders.  See also `folders <#photosdb-folders>`__.

**Note**\ : Currently folder_info is only implemented for Photos 5 (Catalina); will return empty list and output warning if called on earlier database versions.

:raw-html-m2r:`<a name="photosdb-folders">folders</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   folders = photosdb.folders

Returns a list names of top level folder names in the database.

**Note**\ : Currently folders is only implemented for Photos 5 (Catalina); will return empty list and output warning if called on earlier database versions.

:raw-html-m2r:`<a name="photosdb-persons">persons</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   persons = photosdb.persons

Returns a list of the person names (faces) found in the Photos library.  **Note**\ : It is of course possible to have more than one person with the same name, e.g. "Maria Smith", in the database.  ``persons`` assumes these are the same person and will list only one person named "Maria Smith".  If you need more information about persons in the database, see `person_info <#photosdb-person_info>`__.

:raw-html-m2r:`<a name="photosdb-person-info">person_info</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   person_info = photosdb.person_info

Returns a list of `PersonInfo <#personinfo>`__ objects representing persons who appear in photos in the database.

:raw-html-m2r:`<a name="keywords-as-dict">keywords_as_dict</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   keyword_dict = photosdb.keywords_as_dict

Returns a dictionary of keywords found in the Photos library where key is the keyword and value is the count of how many times that keyword appears in the library (ie. how many photos are tagged with the keyword).  Resulting dictionary is in reverse sorted order (e.g. keyword with the highest count is first).

:raw-html-m2r:`<a name="keywords-without-photo">keywords_without_photo</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a list of keywords that are not associated with any photos in the library.

:raw-html-m2r:`<a name="persons-as-dict">persons_as_dict</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   persons_dict = photosdb.persons_as_dict

Returns a dictionary of persons (faces) found in the Photos library where key is the person name and value is the count of how many times that person appears in the library (ie. how many photos are tagged with the person).  Resulting dictionary is in reverse sorted order (e.g. person who appears in the most photos is listed first). **Note**\ : It is of course possible to have more than one person with the same name, e.g. "Maria Smith", in the database.  ``persons_as_dict`` assumes these are the same person and will list only one person named "Maria Smith".  If you need more information about persons in the database, see `person_info <#photosdb-person-info>`__.

:raw-html-m2r:`<a name="albums-as-dict">albums_as_dict</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   albums_dict = photosdb.albums_as_dict

Returns a dictionary of albums found in the Photos library where key is the album name and value is the count of how many photos are in the album.  Resulting dictionary is in reverse sorted order (e.g. album with the most photos is listed first).

**Note**\ : In Photos 5.0 (MacOS 10.15/Catalina), It is possible to have more than one album with the same name in Photos.  Albums with duplicate names are treated as a single album and the photos in each are combined.  For example, if you have two albums named "Wedding" and each has 2 photos, osxphotos will treat this as a single album named "Wedding" with 4 photos in it.

:raw-html-m2r:`<a name="albums-shared-as-dict">albums_shared_as_dict</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   albums_shared_dict = photosdb.albums_shared_as_dict

Returns a dictionary of shared albums (e.g. shared via iCloud photo sharing) found in the Photos library where key is the album name and value is the count of how many photos are in the album.  Resulting dictionary is in reverse sorted order (e.g. album with the most photos is listed first).

**Note**\ : *Photos 5 / MacOS 10.15 only*.  On earlier versions of Photos, prints warning and returns empty dictionary.

:raw-html-m2r:`<a name="photosdb-labels">labels</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns image categorization labels associated with photos in the library as list of str.

**Note**\ : Only valid on Photos 5; on earlier versions, returns empty list. In Photos 5, Photos runs machine learning image categorization against photos in the library and automatically assigns labels to photos such as "People", "Dog", "Water", etc.  A photo may have zero or more labels associated with it.  See also `labels_normalized <#photosdb-labels-normalized>`__.

:raw-html-m2r:`<a name="photosdb-labels-normalized">labels_normalized</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns image categorization labels associated with photos in the library as list of str. Labels are normalized (e.g. converted to lower case).  Use of normalized strings makes it easier to search if you don't how Apple capitalizes a label.

**Note**\ : Only valid on Photos 5; on earlier versions, returns empty list. In Photos 5, Photos runs machine learning image categorization against photos in the library and automatically assigns labels to photos such as "People", "Dog", "Water", etc.  A photo may have zero or more labels associated with it.  See also `labels <#photosdb-labels>`__.

:raw-html-m2r:`<a name="labels-as-dict">labels_as_dict</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns dictionary image categorization labels associated with photos in the library where key is label and value is number of photos in the library with the label.

**Note**\ : Only valid on Photos 5; on earlier versions, logs warning and returns empty dict. In Photos 5, Photos runs machine learning image categorization against photos in the library and automatically assigns labels to photos such as "People", "Dog", "Water", etc.  A photo may have zero or more labels associated with it.  See also `labels_normalized_as_dict <#labels-normalized-as-dict>`__.

:raw-html-m2r:`<a name="labels-normalized-as-dict">labels_normalized_as_dict</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns dictionary of image categorization labels associated with photos in the library where key is normalized label and value is number of photos in the library with that label. Labels are normalized (e.g. converted to lower case).  Use of normalized strings makes it easier to search if you don't how Apple capitalizes a label.

**Note**\ : Only valid on Photos 5; on earlier versions, logs warning and returns empty dict. In Photos 5, Photos runs machine learning image categorization against photos in the library and automatically assigns labels to photos such as "People", "Dog", "Water", etc.  A photo may have zero or more labels associated with it.  See also `labels_as_dict <#labels-as-dict>`__.

:raw-html-m2r:`<a name="library-path">library_path</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   photosdb.library_path

Returns the path to the Photos library as a string

:raw-html-m2r:`<a name="db-path">db_path</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   photosdb.db_path

Returns the path to the Photos database PhotosDB was initialized with

:raw-html-m2r:`<a name="db-version">db_version</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   photosdb.db_version

Returns the version number for Photos library database.  You likely won't need this but it's provided in case needed for debugging. PhotosDB will print a warning to ``sys.stderr`` if you open a database version that has not been tested.

:raw-html-m2r:`<a name="photos-version">photos_version</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   # assumes photosdb is a PhotosDB object (see above)
   photosdb.photos_version

Returns the version number as int for version of Photos that created the library, e.g. 2, 3, 4, 5...

:raw-html-m2r:`<a name="get-db-connection">get_db_connection()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns tuple of (connection, cursor) for the working copy of the Photos database.  This is useful for debugging or prototyping new features.

.. code-block:: python

   photosdb = osxphotos.PhotosDB()
   conn, cursor = photosdb.get_db_connection()

   results = conn.execute(
       "SELECT ZUUID FROM ZGENERICASSET WHERE ZFAVORITE = 1;"
   ).fetchall()

   for row in results:
       # do something
       pass

   conn.close()

:raw-html-m2r:`<a name="executesql">execute(sql)</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Execute sql statement against the Photos database and return a sqlite cursor with the results.

:raw-html-m2r:`<a name="queryoptions">QueryOptions</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

QueryOptions class for `PhotosDB.query() <#photosdbquery>`_

:raw-html-m2r:`<a name="Attributes">Attributes</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

See `queryoptions.py <https://github.com/RhetTbull/osxphotos/blob/master/osxphotos/queryoptions.py>`__ for typing information.


* ``added_after``\ : search for photos added after a given date
* ``added_before``\ : search for photos added before a given date
* ``added_in_last``\ : search for photos added in last X datetime.timedelta
* ``album``\ : list of album names to search for
* ``burst_photos``\ : include all associated burst photos for photos in query results
* ``burst``\ : search for burst photos
* ``cloudasset``\ : search for photos that are managed by iCloud
* ``deleted_only``\ : search only for deleted photos
* ``deleted``\ : also include deleted photos
* ``description``\ : list of descriptions to search for
* ``duplicate``\ : search for duplicate photos
* ``edited``\ : search for edited photos
* ``exif``\ : search for photos with EXIF tags that matches the given data
* ``external_edit``\ : search for photos edited in external apps
* ``favorite``\ : search for favorite photos
* ``folder``\ : list of folder names to search for
* ``from_date``\ : search for photos taken on or after this date
* ``function``\ : list of query functions to evaluate
* ``has_comment``\ : search for photos with comments
* ``has_likes``\ : search for shared photos with likes
* ``has_raw``\ : search for photos with associated raw files
* ``hdr``\ : search for HDR photos
* ``hidden``\ : search for hidden photos
* ``ignore_case``\ : ignore case when searching
* ``in_album``\ : search for photos in an album
* ``incloud``\ : search for cloud assets that are synched to iCloud
* ``is_reference``\ : search for photos stored by reference (that is, they are not managed by Photos)
* ``keyword``\ : list of keywords to search for
* ``label``\ : list of labels to search for
* ``live``\ : search for live photos
* ``location``\ : search for photos with a location
* ``max_size``\ : maximum size of photos to search for
* ``min_size``\ : minimum size of photos to search for
* ``missing_bursts``\ : for burst photos, also include burst photos that are missing
* ``missing``\ : search for missing photos
* ``movies``\ : search for movies
* ``name``\ : list of names to search for
* ``no_comment``\ : search for photos with no comments
* ``no_description``\ : search for photos with no description
* ``no_likes``\ : search for shared photos with no likes
* ``no_location``\ : search for photos with no location
* ``no_keyword``\ : search for photos with no keywords
* ``no_place``\ : search for photos with no place
* ``no_title``\ : search for photos with no title
* ``not_burst``\ : search for non-burst photos
* ``not_cloudasset``\ : search for photos that are not managed by iCloud
* ``not_edited``\ : search for photos that have not been edited
* ``not_favorite``\ : search for non-favorite photos
* ``not_hdr``\ : search for non-HDR photos
* ``not_hidden``\ : search for non-hidden photos
* ``not_in_album``\ : search for photos not in an album
* ``not_incloud``\ : search for cloud asset photos that are not yet synched to iCloud
* ``not_live``\ : search for non-live photos
* ``not_missing``\ : search for non-missing photos
* ``not_panorama``\ : search for non-panorama photos
* ``not_portrait``\ : search for non-portrait photos
* ``not_reference``\ : search for photos not stored by reference (that is, they are managed by Photos)
* ``not_screenshot``\ : search for non-screenshot photos
* ``not_selfie``\ : search for non-selfie photos
* ``not_shared``\ : search for non-shared photos
* ``not_slow_mo``\ : search for non-slow-mo photos
* ``not_time_lapse``\ : search for non-time-lapse photos
* ``panorama``\ : search for panorama photos
* ``person``\ : list of person names to search for
* ``photos``\ : search for photos
* ``place``\ : list of place names to search for
* ``portrait``\ : search for portrait photos
* ``query_eval``\ : list of query expressions to evaluate
* ``rating``\ : list of star ratings to search for (0 = unrated, 1-5 = stars); each value may be an int or a string such as ``"4"`` or a range such as ``"3-5"``
* ``regex``\ : list of regular expressions to search for
* ``screenshot``\ : search for screenshot photos
* ``selected``\ : search for selected photos
* ``selfie``\ : search for selfie photos
* ``shared``\ : search for shared photos
* ``slow_mo``\ : search for slow-mo photos
* ``time_lapse``\ : search for time-lapse photos
* ``title``\ : list of titles to search for
* ``to_date``\ : search for photos taken on or before this date
* ``uti``\ : list of UTIs to search for
* ``uuid``\ : list of uuids to search for
* ``year``\ : search for photos taken in a given year

.. code-block:: python

   """Find all screenshots taken in 2019"""

   import osxphotos

   if __name__ == "__main__":
       photosdb = osxphotos.PhotosDB()
       results = photosdb.query(osxphotos.QueryOptions(screenshot=True, year=[2019]))
       for photo in results:
           print(photo.original_filename, photo.date)

:raw-html-m2r:`<a name="photoinfo">PhotoInfo</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

`PhotosDB.photos() <#photosdbphotos>`__ returns a list of `PhotoInfo <#photoinfo>`__ objects.  Each PhotoInfo object represents a single photo in the Photos library.

:raw-html-m2r:`<a name="photoinfo-uuid">uuid</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the universally unique identifier (uuid) of the photo.  This is how Photos keeps track of individual photos within the database.

:raw-html-m2r:`<a name="filename">filename</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the current filename of the photo on disk.  See also `original_filename <#original-filename>`_

:raw-html-m2r:`<a name="original-filename">original_filename</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the original filename of the photo when it was imported to Photos.  **Note**\ : Photos 5.0+ renames the photo when it adds the file to the library using UUID.  See also `filename <#filename>`_

:raw-html-m2r:`<a name="date">date</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the create date of the photo as a timezone aware datetime.datetime object

:raw-html-m2r:`<a name="tzoffset">tzoffset</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the timezone offset from UTC in seconds for the Photo creation date

:raw-html-m2r:`<a name="tzname">tzname</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the timezone name for the Photos creation date

:raw-html-m2r:`<a name="date-original">date_original</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the original creation date of the photo as a timezone aware datetime.datetime object.
If user changed the photo's date in Photos, this will return the original date Photos assigned
as the creation date at the time of import. The original date is stored by Photos at import time
from the date in the photo's EXIF data. If this is not set (photo had no EXIF date or photo was
imported on an older version of macOS that did not store original date) then ``date_original``
returns the same value as ``date``.

Photos 5+ only; on Photos < 5.0, this will return the same value as ``date``.

:raw-html-m2r:`<a name="date-added">date_added</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the date the photo was added to the Photos library as a timezone aware datetime.datetime object in the local timezone, or None if the data added cannot be determined

:raw-html-m2r:`<a name="date-modified">date_modified</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the modification date of the photo as a timezone aware atetime.datetime object in the local timezone or None if photo has no modification date

:raw-html-m2r:`<a name="description">description</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the description of the photo

:raw-html-m2r:`<a name="title">title</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the title of the photo

:raw-html-m2r:`<a name="keywords">keywords</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a list of keywords (e.g. tags) applied to the photo

:raw-html-m2r:`<a name="photoinfo-albums">albums</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a list of albums the photo is contained in. See also `album_info <#photoinfo-album-info>`__.

:raw-html-m2r:`<a name="photoinfo-album-info">album_info</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a list of `AlbumInfo <#albuminfo>`__ objects representing the albums the photo is contained in or empty list of the photo is not in any albums.  See also `albums <#photoinfo-albums>`__.

:raw-html-m2r:`<a name="import-info">import_info</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns an `ImportInfo <#importinfo>`__ object representing the import session associated with the photo or ``None`` if there is no associated import session.

:raw-html-m2r:`<a name="project-info">project_info</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a list of `ProjectInfo <#projectinfo>`__ objects representing projects/creations (cards, calendars, etc.) the photo is contained in or empty list if there are no projects associated with the photo.

:raw-html-m2r:`<a name="persons">persons</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a list of the names of the persons in the photo

:raw-html-m2r:`<a name="photoinfo-personinfo">person_info</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a list of `PersonInfo <#personinfo>`__ objects representing persons in the photo.  Each PersonInfo object is associated with one or more FaceInfo objects.

:raw-html-m2r:`<a name="photoinfo-face-info">face_info</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a list of `FaceInfo <#faceinfo>`__ objects representing faces in the photo.  Each face is associated with the a PersonInfo object.

:raw-html-m2r:`<a name="path">path</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the absolute path to the photo on disk as a string.  **Note**\ : this returns the path to the *original* unedited file (see `hasadjustments <#hasadjustments>`__\ ).  If the file is missing on disk, path=\ ``None`` (see `ismissing <#ismissing>`__\ ).

:raw-html-m2r:`<a name="path-edited">path_edited</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the absolute path to the edited photo on disk as a string.  If the photo has not been edited, returns ``None``.  See also `path <#path>`__ and `hasadjustments <#hasadjustments>`__.

**Note**\ : will also return None if the edited photo is missing on disk.

:raw-html-m2r:`<a name="path-derivatives">path_derivatives</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of paths to any derivative preview images associated with the photo. The list of returned paths is sorted in descending order by size (the largest, presumably highest quality) preview image will be the first element in the returned list. These will be named something like this on Photos 5+:


* ``F19E06B8-A712-4B5C-907A-C007D37BDA16_1_101_o.jpeg``
* ``F19E06B8-A712-4B5C-907A-C007D37BDA16_1_102_o.jpeg``
* ``F19E06B8-A712-4B5C-907A-C007D37BDA16_1_105_c.jpeg``

On Photos <=4, they'll be named something like:


* ``UNADJUSTEDNONRAW_mini_6.jpg``
* ``UNADJUSTEDNONRAW_thumb_6.jpg``
* ``Y6OofYkbR96spbS6XgwOQw_mini_1.jpg``

I've not yet decoded the suffixes to know which preview is used for which purpose but in general, if you look for the largest file, you'll get the highest resolution preview. Note that video files and Live images may have both a ``.mov`` video preview as well as a ``.jpeg`` still-image preview (the JPEG file is the one Photos displays as the "cover" for the video.)

Returns empty list if no deri images are found.

:raw-html-m2r:`<a name="path-raw">path_raw</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the absolute path to the associated raw photo on disk as a string, if photo is part of a RAW+JPEG pair, otherwise returns None.  See `notes on Raw Photos <#raw-photos>`__.

:raw-html-m2r:`<a name="has-raw">has_raw</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns True if photo has an associated raw image, otherwise False. (e.g. Photo is a RAW+JPEG pair). See also `is_raw <#israw>`__ and `notes on Raw Photos <#raw-photos>`__.

:raw-html-m2r:`<a name="israw">israw</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns True if photo is a raw image. E.g. it was imported as a single raw image, not part of a RAW+JPEG pair.  See also `has_raw <#has-raw>`__ and .

:raw-html-m2r:`<a name="raw-original">raw_original</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns True if associated raw image and the raw image is selected in Photos via "Use RAW as Original", otherwise returns False.  See `notes on Raw Photos <#raw-photos>`__.

:raw-html-m2r:`<a name="height">height</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns height of the photo in pixels.  If image has been edited, returns height of the edited image, otherwise returns height of the original image.  See also `original_height <#original-height>`__.

:raw-html-m2r:`<a name="width">width</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns width of the photo in pixels.  If image has been edited, returns width of the edited image, otherwise returns width of the original image.  See also `original_width <#original-width>`__.

:raw-html-m2r:`<a name="orientation">orientation</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns EXIF orientation value of the photo as integer.  If image has been edited, returns orientation of the edited image, otherwise returns orientation of the original image. See also `original_orientation <#original-orientation>`__.  If orientation cannot be determined, returns 0 (this happens if osxphotos cannot decode the adjustment info for an edited image).

:raw-html-m2r:`<a name="original-height">original_height</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns height of the original photo in pixels. See also `height <#height>`__.

:raw-html-m2r:`<a name="original-width">original_width</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns width of the original photo in pixels. See also `width <#width>`__.

:raw-html-m2r:`<a name="original-orientation">original_orientation</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns EXIF orientation value of the original photo as integer. See also `orientation <#orientation>`__.

:raw-html-m2r:`<a name="original-filesize">original_filesize</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns size of the original photo in bytes as integer.

:raw-html-m2r:`<a name="ismissing">ismissing</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns ``True`` if the original image file is missing on disk, otherwise ``False``.  This can occur if the file has been uploaded to iCloud but not yet downloaded to the local library or if the file was deleted or imported from a disk that has been unmounted and user hasn't enabled "Copy items to the Photos library" in Photos preferences. **Note**\ : this status is computed based on data in the Photos library and ``ismissing`` does not verify if the photo is actually missing. See also `path <#path>`__.

:raw-html-m2r:`<a name="hasadjustments">hasadjustments</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns ``True`` if the picture has been edited, otherwise ``False``

:raw-html-m2r:`<a name="adjustments">adjustments</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

On Photos 5+, returns an `AdjustmentsInfo <#adjustmentsinfo>`__ object representing the adjustments (edits) to the photo or None if there are no adjustments.  On earlier versions of Photos, always returns None.

:raw-html-m2r:`<a name="adjustment_type">adjustment_type</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the adjustment type as an int or None. See also `adjustments <#adjustments>`__. For photos without and adjustment this is usually 0; for photos with adjustments made by the user, this is usually 1 or 2. For photos where the phone camera made an automatic adjustment (for example, user is shooting in 16:9 aspect), this is usually 3. The value also appears to be 3 for slow-motion videos and some other media types, even if no adjustments have been made. See also `adjustments <#adjustments>`__.

:raw-html-m2r:`<a name="external-edit">external_edit</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns ``True`` if the picture was edited in an external editor (outside Photos.app), otherwise ``False``

:raw-html-m2r:`<a name="favorite">favorite</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns ``True`` if the picture has been marked as a favorite, otherwise ``False``\ ; for iPhoto always returns False

:raw-html-m2r:`<a name="flagged">flagged</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns ``True`` if the picture has been marked as flagged otherwise ``False`` (iPhoto only, returns False for Photos)

:raw-html-m2r:`<a name="rating">rating</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns star rating of photo as int from 0 to 5; 0 means the photo is unrated. Photos added star ratings in macOS 27; for libraries created by earlier versions of Photos, always returns 0. For iPhoto libraries, returns the iPhoto star rating.

:raw-html-m2r:`<a name="hidden">hidden</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns ``True`` if the picture has been marked as hidden, otherwise ``False``

:raw-html-m2r:`<a name="visible">visible</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns ``True`` if the picture is visible in library, otherwise ``False``.  e.g. non-selected burst photos are not hidden but also not visible

:raw-html-m2r:`<a name="intrash">intrash</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns ``True`` if the picture is in the trash ('Recently Deleted' folder), otherwise ``False``

:raw-html-m2r:`<a name="date-trashed">date_trashed</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the date the photo was placed in the trash as a timezone aware datetime.datetime object in the local timezone or None if photo is not in the trash

:raw-html-m2r:`<a name="location">location</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns latitude and longitude as a tuple of floats (latitude, longitude).  If location is not set, latitude and longitude are returned as ``None``

:raw-html-m2r:`<a name="latitude">latitude</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns latitude as a float or ``None``.

:raw-html-m2r:`<a name="longitude">longitude</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns longitude as a float or ``None``.

:raw-html-m2r:`<a name="place">place</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a `PlaceInfo <#placeinfo>`__ object with reverse geolocation data or None if there is the photo has no reverse geolocation information.

:raw-html-m2r:`<a name="shared">shared</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns True if photo is in a shared album, otherwise False.

**Note**\ : *Only valid on Photos 5 / MacOS 10.15+; on Photos <= 4, returns None.*

:raw-html-m2r:`<a name="owner">owner</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns full name of the photo owner (person who shared the photo) for shared photos or None if photo is not shared. Also returns None if you are the person who shared the photo.

**Note**\ : *Only valid on Photos 5 / MacOS 10.15+; on Photos <= 4, returns None.*

:raw-html-m2r:`<a name="comments">comments</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of `CommentInfo <#commentinfo>`__ objects for comments on shared photos or empty list if no comments.

**Note**\ : *Only valid on Photos 5 / MacOS 10.15+; on Photos <= 4, returns empty list.*

:raw-html-m2r:`<a name="likes">likes</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of `LikeInfo <#likeinfo>`__ objects for likes on shared photos or empty list if no likes.

**Note**\ : *Only valid on Photos 5 / MacOS 10.15+; on Photos <= 4, returns empty list.*

:raw-html-m2r:`<a name="isreference">isreference</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns ``True`` if the original image file is a referenced file (imported without copying to the Photos library) otherwise returns ``False``.

:raw-html-m2r:`<a name="isphoto">isphoto</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns True if type is photo/still image, otherwise False

:raw-html-m2r:`<a name="ismovie">ismovie</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns True if type is movie/video, otherwise False

:raw-html-m2r:`<a name="iscloudasset">iscloudasset</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns True if photo is a cloud asset, that is, it is in a library synched to iCloud.  See also `incloud <#incloud>`_

:raw-html-m2r:`<a name="incloud">incloud</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns True if photo is a `cloud asset <#iscloudasset>`__ and is synched to iCloud otherwise False if photo is a cloud asset and not yet synched to iCloud. Returns None if photo is not a cloud asset.

**Note**\ : Applies to master (original) photo only.  It's possible for the master to be in iCloud but a local edited version is not yet synched to iCloud. ``incloud`` provides status of only the master photo.  osxphotos does not yet provide a means to determine if the edited version is in iCloud.  If you need this feature, please open an `issue <https://github.com/RhetTbull/osxphotos/issues>`__.

:raw-html-m2r:`<a name="syndicated">syndicated</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Return true if photo was shared via syndication (e.g. via Messages, etc.); these are photos that appear in "Shared with you" album. Photos 7+ only; returns None if not Photos 7+.

:raw-html-m2r:`<a name="saved-to-library">saved_to_library</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Return True if syndicated photo has been saved to library; returns False if photo is not syndicated or has not been saved to the library.
Syndicated photos are photos that appear in "Shared with you" album. Photos 7+ only; returns None if not Photos 7+.

:raw-html-m2r:`<a name="shared-moment">shared_moment</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Return True if photo is part of a shared moment, otherwise False.  Shared moments are created when multiple photos are shared via iCloud. (e.g. in Messages)

:raw-html-m2r:`<a name="shared-library">shared_library</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Return True if photo is included in shared iCloud library, otherwise False. Photos 8+ only; returns False if not Photos 8+.

:raw-html-m2r:`<a name="share-participant-info">share_participant_info</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of ShareParticipant objects with information on who the photo in shared iCloud library is shared with (Photos 8+ only). ``ShareParticipant.asdict()`` returns the participant's details as a dict; ``asdict(shallow=False)`` and ``json(shallow=False)`` include them under ``share_participant_info``.

:raw-html-m2r:`<a name="share-participants">share_participants</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of names of people the photo in shared iCloud library is shared with (Photos 8+ only). ``asdict(shallow=False)`` and ``json(shallow=False)`` include this list under ``share_participants``.

:raw-html-m2r:`<a name="uti">uti</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns Uniform Type Identifier (UTI) for the current version of the image, for example: 'public.jpeg' or 'com.apple. quicktime-movie'.  If the image has been edited, ``uti`` will return the UTI for the edited image, otherwise it will return the UTI for the original image.

:raw-html-m2r:`<a name="uti-original">uti_original</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the Uniform Type Identifier (UTI) for the original image or movie, such as ``public.jpeg`` or ``com.apple.quicktime-movie``. Returns ``None`` when the original type cannot be determined.

:raw-html-m2r:`<a name="uti-edited">uti_edited</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns Uniform Type Identifier (UTI) for the edited image, for example: 'public.jpeg'.  Returns None if the photo does not have adjustments.

:raw-html-m2r:`<a name="uti-raw">uti_raw</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns Uniform Type Identifier (UTI) for the associated raw image, if there is one; for example, 'com.canon.cr2-raw-image'.  If the image is raw but not part of a RAW+JPEG pair, ``uti_raw`` returns None.  In this case, use ``uti``\ , or ``uti_original``.  See also `has_raw <#has-raw>`__ and `notes on Raw Photos <#raw-photos>`__.

:raw-html-m2r:`<a name="burst">burst</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns True if photos is a burst image (e.g. part of a set of burst images), otherwise False.
See `burst_photos <#burst-photos>`_

:raw-html-m2r:`<a name="burst-selected">burst_selected</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns True if photo is a burst photo and has been selected from the burst set by the user, otherwise False.

:raw-html-m2r:`<a name="burst-key">burst_key</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns True if photo is a burst photo and is the key image for the burst set (the image that Photos shows on top of the burst stack), otherwise False.

:raw-html-m2r:`<a name="burst-default-pick">burst_default_pick</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns True if photo is a burst image and is the photo that Photos selected as the default image for the burst set, otherwise False.

:raw-html-m2r:`<a name="burst-photos">burst_photos</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If photo is a burst image (see `burst <#burst>`__\ ), returns a list of PhotoInfo objects for all other photos in the same burst set. If not a burst image, returns empty list.

Example below gets list of all photos that are bursts, selects one of of them and prints out the names of the other images in the burst set.  `PhotosDB.photos() <#photosdbphotos>`__ will only return the photos in the burst set that the user `selected <https://support.apple.com/guide/photos/view-photo-bursts-phtde06a275d/mac>`__ using "Make a Selection..." in Photos or the key image Photos selected if the user has not yet made a selection.  This is similar to how Photos displays and counts burst photos.  Using ``burst_photos`` you can access the other images in the burst set to export them, etc.

.. code-block:: pycon

   >>> import osxphotos
   >>> photosdb = osxphotos.PhotosDB("/Users/smith/Pictures/Photos Library.photoslibrary")
   >>> bursts = [p for p in photosdb.photos() if p.burst]
   >>> burst_photo = bursts[5]
   >>> len(burst_photo.burst_photos)
   4
   >>> burst_photo.original_filename
   'IMG_9851.JPG'
   >>> for photo in burst_photo.burst_photos:
   ...     print(photo.original_filename)
   IMG_9853.JPG
   IMG_9852.JPG
   IMG_9854.JPG
   IMG_9855.JPG

:raw-html-m2r:`<a name="photoinfo-burst-albums">burst_albums</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If photo is burst photo, returns list of albums it is contained in as well as any albums the key photo is contained in, otherwise returns ``PhotoInfo.albums``.

If a burst photo which has unselected burst images (e.g. the burst images are in the library but haven't been selected by the user using the "Make a selection" feature) is placed in a an album, Photos treats only the selected "key" photo as in the album.  The unselected burst images, while associated with the photo in the album, are not technically in the album.  If you are handling one of these unselected burst photos and want to know which album it would be in based on which albums it's selected key images are in, use ``burst_albums``. See also `burst_album_info <#photoinfo-burst-album-info>`__ and `albums <#photoinfo-albums>`__.

:raw-html-m2r:`<a name="photoinfo-burst-album-info">burst_album_info</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If photo is non-selected burst photo, teturns a list of `AlbumInfo <#albuminfo>`__ objects representing the albums any other photos in the same burst set are contained in.  Otherwise, returns ``PhotoInfo.album_info``. See also `burst_albums <#photoinfo-burst-albums>`__ and `album_info <#photoinfo-album-info>`__.

:raw-html-m2r:`<a name="live-photo">live_photo</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns True if photo is an Apple live photo (ie. it has an associated "live" video component), otherwise returns False.  See `path_live_photo <#path-live-photo>`__.

:raw-html-m2r:`<a name="path-live-photo">path_live_photo</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the path to the live video component of a `live photo <#live-photo>`__. If photo is not a live photo, returns None.

**Note**\ : will also return None if the live video component is missing on disk. It's possible that the original photo may be on disk (\ `ismissing <#ismissing>`__\ ==False) but the video component is missing, likely because it has not been downloaded from iCloud.

:raw-html-m2r:`<a name="path-edited-live-photo">path_edited_live_photo</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the path to the edited live video component of an edited `live photo <#live-photo>`__. If photo is not a live photo or not edited, returns None.

:raw-html-m2r:`<a name="portrait">portrait</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns True if photo was taken in iPhone portrait mode, otherwise False.

:raw-html-m2r:`<a name="hdr">hdr</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns True if photo was taken in High Dynamic Range (HDR) mode, otherwise False.

:raw-html-m2r:`<a name="selfie">selfie</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns True if photo is a selfie (taken with front-facing camera), otherwise False.

**Note**\ : Only implemented for Photos version 3.0+.  On Photos version < 3.0, returns None.

:raw-html-m2r:`<a name="time-lapse">time_lapse</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns True if photo is a time lapse video, otherwise False.

:raw-html-m2r:`<a name="panorama">panorama</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns True if photo is a panorama, otherwise False.

**Note**\ : The result of ``PhotoInfo.panorama`` will differ from the "Panoramas" Media Types smart album in that it will also identify panorama photos from older phones that Photos does not recognize as panoramas.

:raw-html-m2r:`<a name="slow-mo">slow_mo</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns True if photo is a slow motion video, otherwise False

:raw-html-m2r:`<a name="photoinfo-labels">labels</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns image categorization labels associated with the photo as list of str.

**Note**\ : Only valid on Photos 5; on earlier versions, returns empty list. In Photos 5, Photos runs machine learning image categorization against photos in the library and automatically assigns labels to photos such as "People", "Dog", "Water", etc.  A photo may have zero or more labels associated with it.  See also `labels_normalized <#photoinfo-labels-normalized>`__.

:raw-html-m2r:`<a name="photoinfo-labels-normalized">labels_normalized</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns image categorization labels associated with the photo as list of str. Labels are normalized (e.g. converted to lower case).  Use of normalized strings makes it easier to search if you don't how Apple capitalizes a label. For example:

.. code-block:: python

   import osxphotos

   photosdb = osxphotos.PhotosDB()
   for photo in photosdb.photos():
       if "statue" in photo.labels_normalized:
           print(f"I found a statue! {photo.original_filename}")

**Note**\ : Only valid on Photos 5+; on earlier versions, returns empty list. In Photos 5+, Photos runs machine learning image categorization against photos in the library and automatically assigns labels to photos such as "People", "Dog", "Water", etc.  A photo may have zero or more labels associated with it.  See also `labels <#labels>`__.

:raw-html-m2r:`<a name="photoinfo-searchinfo">search_info</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns `SearchInfo <#searchinfo>`__ object that represents search metadata for the photo.

**Note**\ : Only valid on Photos 5+; on ealier versions, returns None.

:raw-html-m2r:`<a name="photoinfo-search-info-normalized">search_info_normalized</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns `SearchInfo <#searchinfo>`__ object that represents normalized search metadata for the photo.  This returns a SearchInfo object just as ``search_info`` but all the properties of the object return normalized text (converted to lowercase).

**Note**\ : Only valid on Photos 5+; on ealier versions, returns None.

:raw-html-m2r:`<a name="photoinfo-exif-info">exif_info</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns an `ExifInfo <#exifinfo>`__ object with EXIF details from the Photos database.  See `ExifInfo <#exifinfo>`__ for additional details.

**Note**\ : Only valid on Photos 5+; on earlier versions, returns ``None``.  The EXIF details returned are a subset of the actual EXIF data in a typical image.  At import Photos stores this subset in the database and it's this stored data that ``exif_info`` returns.

See also ``exiftool``.

:raw-html-m2r:`<a name="photoinfo-exiftool">exiftool</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns an `ExifToolCaching <#exiftool>`__ object for the photo which provides an interface to `exiftool <https://exiftool.org/>`__ allowing you to read the actual EXIF data in the image file inside the Photos library.  If `exif_info <#exifinfo>`__ doesn't give you all the data you need, you can use ``exiftool`` to read the entire EXIF contents of the image.

If the file is missing from the library (e.g. not downloaded from iCloud), returns None.

exiftool must be installed in the path for this to work.  If exiftool cannot be found in the path, calling ``exiftool`` will log a warning and return ``None``.  You can check the exiftool path using ``osxphotos.exiftool.get_exiftool_path`` which will raise FileNotFoundError if exiftool cannot be found.

.. code-block:: pycon

   >>> import osxphotos
   >>> osxphotos.exiftool.get_exiftool_path()
   '/usr/local/bin/exiftool'
   >>>

``ExifToolCaching`` provides the following methods:


* `asdict(tag_groups=True)`: returns all EXIF metadata found in the file as a dictionary in following form (Note: this shows just a subset of available metadata).  See `exiftool <https://exiftool.org/>`__ documentation to understand which metadata keys are available. If ``tag_groups`` is True (default) dict keys are in form "GROUP:TAG", e.g. "IPTC:Keywords". If ``tag_groups`` is False, dict keys do not have group names, e.g. "Keywords".

.. code-block:: python

   {
       "Composite:Aperture": 2.2,
       "Composite:GPSPosition": "-34.9188916666667 138.596861111111",
       "Composite:ImageSize": "2754 2754",
       "EXIF:CreateDate": "2017:06:20 17:18:56",
       "EXIF:LensMake": "Apple",
       "EXIF:LensModel": "iPhone 6s back camera 4.15mm f/2.2",
       "EXIF:Make": "Apple",
       "XMP:Title": "Elder Park",
   }


* ``json()``\ : returns same information as ``asdict()`` but as a serialized JSON string.

The ``ExifToolCaching`` class caches values read from the photo via ``exiftool`` and is read-only.  This speeds access to the underlying EXIF data but any changes made to the EXIF data in the image will not be reflected in subsequent calls to ``exiftool``.  In practice, the images in the Photos Library should not be modified after import so this is unlikely to cause any issues.

**Caution**\ : I caution against writing new EXIF data to photos in the Photos library because this will overwrite the original copy of the photo and could adversely affect how Photos behaves.  ``exiftool.asdict()`` is useful for getting access to all the photos information but if you want to write new EXIF data, I recommend you export the photo first then write the data.  `PhotoInfo.export() <#photoinfo-export>`__ does this if called with ``exiftool=True``.

:raw-html-m2r:`<a name="score">score</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a `ScoreInfo <#scoreinfo>`__ data class object which provides access to the computed aesthetic scores for each photo.

**Note**\ : Valid only for Photos 5; returns None for earlier Photos versions.

:raw-html-m2r:`<a name="duplicates">duplicates</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of PhotoInfo objects for *possible* duplicates or empty list if no matching duplicates.  Photos are considered possible duplicates if the photo's original file size, date created, height, and width match another those of another photo.  This does not do a byte-for-byte comparison or compute a hash which makes it fast and allows for identification of possible duplicates even if originals are not downloaded from iCloud.  The signature-based approach should be robust enough to match duplicates created either through the "duplicate photo" menu item or imported twice into the library but you should not rely on this 100% for identification of all duplicates.

:raw-html-m2r:`<a name="cloud-guid">cloud_guid</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

For photos in iCloud, returns the cloud GUID for the photo.  This is the unique identifier for the photo in iCloud.  For photos not in iCloud, returns None.

:raw-html-m2r:`<a name="cloud-owner-hashed-id">cloud_owner_hashed_id</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

For shared photos, returns the hashed ID of the owner of the shared photo.  For photos not shared, returns None.

:raw-html-m2r:`<a name="fingerprint">fingerprint</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a unique fingerprint for the original photo file.  This is a hash of the original photo file and is useful for finding duplicates or correlating photos across multiple libraries.

:raw-html-m2r:`<a name="hexdigest">hexdigest</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a unique digest of the photo's properties and metadata; useful for detecting changes in any property/metadata of the photo.

:raw-html-m2r:`<a name="media_analysis">media_analysis</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a dict of metadata generated by the mediaanalysisd process. This includes quality metrics and AI generated captions. Photos 5+ only.

:raw-html-m2r:`<a name="ai_caption">ai_caption</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a str of the AI generated caption if one exists, otherwise empty str. The Photos media analysis process (mediaanalysisd) generates these.  Photos 5+ only.

:raw-html-m2r:`<a name="tables">tables()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a PhotoTables object which provides access to the underlying SQLite database tables for the photo.
See `PhotoTables <#phototables>`__ for more details. This is useful for debugging or developing new features but
is not intended for general use.

:raw-html-m2r:`<a name="json">json()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a JSON representation of all photo info.

:raw-html-m2r:`<a name="asdict">asdict()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a dictionary representation of all photo info.

:raw-html-m2r:`<a name="photoinfo-export">export()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``export(dest, filename=None, edited=False, live_photo=False, export_as_hardlink=False, overwrite=False, increment=True, sidecar_json=False, sidecar_exiftool=False, sidecar_xmp=False, use_photos_export=False, use_photokit=True, timeout=120, exiftool=False, use_albums_as_keywords=False, use_persons_as_keywords=False)``

Export photo from the Photos library to another destination on disk.


* dest: must be valid destination path as str (or exception raised).
* filename (optional): name of picture as str; if not provided, will use current filename.  **NOTE**\ : if provided, user must ensure file extension (suffix) is correct. For example, if photo is .CR2 file, edited image may be .jpeg.  If you provide an extension different than what the actual file is, export will print a warning but will happily export the photo using the incorrect file extension.  e.g. to get the extension of the edited photo, look at `PhotoInfo.path_edited <#path-edited>`__.
* edited: bool; if True (default=False), will export the edited version of the photo (or raise exception if no edited version)
* export_as_hardlink: bool; if True (default=False), will hardlink files instead of copying them
* overwrite: bool; if True (default=False), will overwrite files if they alreay exist
* live_photo: bool; if True (default=False), will also export the associted .mov for live photos; exported live photo will be named filename.mov
* increment: bool; if True (default=True), will increment file name until a non-existent name is found
* sidecar_json: (bool, default = False); if True will also write a json sidecar with metadata in format readable by exiftool; sidecar filename will be dest/filename.json where filename is the stem of the photo name
* sidecar_json: (bool, default = False); if True will also write a json sidecar with metadata in format readable by exiftool; sidecar filename will be dest/filename.json where filename is the stem of the photo name; resulting json file will include tag group names (e.g. ``exiftool -G -j``\ )
* sidecar_exiftool: (bool, default = False); if True will also write a json sidecar with metadata in format readable by exiftool; sidecar filename will be dest/filename.json where filename is the stem of the photo name; resulting json file will not include tag group names (e.g. ``exiftool -j``\ )
* sidecar_xmp: (bool, default = False); if True will also write a XMP sidecar with metadata; sidecar filename will be dest/filename.xmp where filename is the stem of the photo name
* use_photos_export: (bool, default=False); if True will attempt to export photo via AppleScript or PhotoKit interaction with Photos
* use_photokit: (bool, default=True); if True will attempt to export photo via photokit instead of AppleScript when used with use_photos_export
* timeout: (int, default=120) timeout in seconds used with use_photos_export
* exiftool: (bool, default = False) if True, will use `exiftool <https://exiftool.org/>`__ to write metadata directly to the exported photo; exiftool must be installed and in the system path
* use_albums_as_keywords: (bool, default = False); if True, will use album names as keywords when exporting metadata with exiftool or sidecar
* use_persons_as_keywords: (bool, default = False); if True, will use person names as keywords when exporting metadata with exiftool or sidecar

Returns: list of paths to exported files. More than one file could be exported, for example if live_photo=True, both the original image and the associated .mov file will be exported

Raises: ``FileNotFoundError`` if no file was exported, for example if the requested version of the photo is missing from disk. `PhotoExporter.export() <#photoexporter-export>`__ does not raise in this case and reports the file in ``ExportResults.missing``.

The json sidecar file can be used by exiftool to apply the metadata from the json file to the image.  For example:

.. code-block:: python

   import osxphotos

   photosdb = osxphotos.PhotosDB("/Users/smith/Pictures/Photos Library.photoslibrary")
   photos = photosdb.photos()
   photos[0].export("/tmp", "photo_name.jpg", sidecar_json=True)

Then

``exiftool -j=photo_name.json photo_name.jpg``

If overwrite=False and increment=False, export will fail if destination file already exists

:raw-html-m2r:`<a name="rendertemplate">render_template(template_str, options=None)</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Render template string for photo.  none_str is used if template substitution results in None value and no default specified.


* ``template_str``\ : str in metadata template language (MTL) format. See also `Template System <#template-system>`__ table. See notes below regarding specific details of the syntax.
* ``options``\ : an optional osxphotos.phototemplate.RenderOptions object specifying the options to pass to the rendering engine.

``RenderOptions`` has the following properties:


* template: str template
* none\ *str: str to use default for None values, default is '*\ '
* path_sep: optional string to use as path separator, default is os.path.sep
* expand_inplace: expand multi-valued substitutions in-place as a single string instead of returning individual strings
* inplace_sep: optional string to use as separator between multi-valued keywords with expand_inplace; default is ','
* filename: if True, template output will be sanitized to produce valid file name
* dirname: if True, template output will be sanitized to produce valid directory name
* strip: if True, strips leading/trailing whitespace from rendered templates
* edited_version: set to True if you want {edited_version} to resolve to True (e.g. exporting edited version of photo)
* export_dir: set to the export directory if you want to evalute {export_dir} template
* filepath: set to value for filepath of the exported photo if you want to evaluate {filepath} template
* quote: quote path templates for execution in the shell

Returns a tuple of (rendered, unmatched) where rendered is a list of rendered strings with all substitutions made and unmatched is a list of any strings that resembled a template substitution but did not match a known substitution. E.g. if template contained "{foo}", unmatched would be ["foo"].  If there are unmatched strings, rendered will be [].  E.g. a template statement must fully match or will result in error and return all unmatched fields in unmatched.

e.g. ``photo.render_template("{created.year}/{foo}")`` would return ``([],["foo"])``

Some substitutions, notably ``album``\ , ``keyword``\ , and ``person`` could return multiple values, hence a new string will be return for each possible substitution (hence why a list of rendered strings is returned).  For example, a photo in 2 albums: 'Vacation' and 'Family' would result in the following rendered values if template was "{created.year}/{album}" and created.year == 2020: ``["2020/Vacation","2020/Family"]``

See `Template System <#template-system>`__ for additional details.

:raw-html-m2r:`<a name="photoinfo-detected-text">detected_text(confidence_threshold=TEXT_DETECTION_CONFIDENCE_THRESHOLD)</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Detects text in photo and returns lists of results as (detected text, confidence)


* ``confidence_threshold``\ : float between 0.0 and 1.0. If text detection confidence is below this threshold, text will not be returned. Default is ``osxphotos._constants.TEXT_DETECTION_CONFIDENCE_THRESHOLD``

If photo is edited, uses the edited photo, otherwise the original; falls back to the preview image if neither edited or original is available.

Returns: list of (detected text, confidence) tuples.

Note: This is *not* the same as Live Text in macOS Monterey.  When using ``detected_text()``\ , osxphotos will use Apple's `Vision framework <https://developer.apple.com/documentation/vision/recognizing_text_in_images?language=objc>`__ to perform text detection on the image.  On my circa 2013 MacBook Pro, this takes about 2 seconds per image.  ``detected_text()`` does memoize the results for a given ``confidence_threshold`` so repeated calls will not re-process the photo.  This works only on macOS Catalina (10.15) or later.

See also `Text Detection <#textdetection>`__.

:raw-html-m2r:`<a name="exifinfo">ExifInfo</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

`PhotosInfo.exif_info <#photoinfo-exif-info>`__ returns an ``ExifInfo`` object with some EXIF data about the photo (Photos 5 only).  ``ExifInfo`` contains the following properties:

.. code-block:: python

       flash_fired: bool
       iso: int
       metering_mode: int
       sample_rate: int
       track_format: int
       white_balance: int
       aperture: float
       bit_rate: float
       duration: float
       exposure_bias: float
       focal_length: float
       fps: float
       latitude: float
       longitude: float
       shutter_speed: float
       camera_make: str
       camera_model: str
       codec: str
       lens_model: str
       date: datetime.datetime | None
       tzoffset: int | None
       tzname: str | None

For example:

.. code-block:: python

   import osxphotos

   nikon_photos = [
       p
       for p in osxphotos.PhotosDB().photos()
       if p.exif_info.camera_make and "nikon" in p.exif_info.camera_make.lower()
   ]

:raw-html-m2r:`<a name="albuminfo">AlbumInfo</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

`PhotosDB.album_info <#photosdb-albuminfo>`__ and `PhotoInfo.album_info <#photoinfo-album-info>`__ return a list of AlbumInfo objects.  Each AlbumInfo object represents a single album in the Photos library.

:raw-html-m2r:`<a name="albuminfo-uuid">uuid</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the universally unique identifier (uuid) of the album.  This is how Photos keeps track of individual objects within the database.

:raw-html-m2r:`<a name="title">title</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the title or name of the album.

:raw-html-m2r:`<a name="albumphotos">photos</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a list of `PhotoInfo <#photoinfo>`__ objects representing each photo contained in the album sorted in the same order as in Photos. (e.g. if photos were manually sorted in the Photos albums, photos returned by ``photos`` will be in same order as they appear in the Photos album)

:raw-html-m2r:`<a name="creation-date">creation_date</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the creation date as a timezone aware datetime.datetime object of the album.

:raw-html-m2r:`<a name="start-date">start_date</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the date of earliest photo in the album as a timezone aware datetime.datetime object.

:raw-html-m2r:`<a name="end-date">end_date</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the date of latest photo in the album as a timezone aware datetime.datetime object.

:raw-html-m2r:`<a name="folder-list">folder_list</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a hierarchical list of `FolderInfo <#folderinfo>`__ objects representing the folders the album is contained in.  For example, if album "AlbumInFolder" is in SubFolder2 of Folder1 as illustrated below, would return a list of ``FolderInfo`` objects representing ["Folder1", "SubFolder2"]

.. code-block:: text

   Photos Library
   ├── Folder1
       ├── SubFolder1
       ├── SubFolder2
           └── AlbumInFolder

:raw-html-m2r:`<a name="folder-names">folder_names</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a hierarchical list of names of the folders the album is contained in.  For example, if album is in SubFolder2 of Folder1 as illustrated below, would return ["Folder1", "SubFolder2"].

.. code-block:: text

   Photos Library
   ├── Folder1
       ├── SubFolder1
       ├── SubFolder2
           └── AlbumInFolder

:raw-html-m2r:`<a name="parent">parent</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a `FolderInfo <#folderinfo>`__ object representing the albums parent folder or ``None`` if album is not a in a folder.

:raw-html-m2r:`<a name="owner">owner</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns full name of the album owner (person who shared the album) for shared albums or None if album is not shared.

**Note**\ : *Only valid on Photos 5 / MacOS 10.15+; on Photos <= 4, returns None.*\ Only valid on Photos 5 / MacOS 10.15*

:raw-html-m2r:`<a name="albuminfo_library_list_order">library_list_order</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a tuple of ints indicating relative order that album or folder appears in the Photos sidebar. This can be used to sort the albums in the same order as they appear in Photos. The tuple for albums in nested folders include the relative order for each parent folder, starting with the top-most folder. This can be used directly as the ``sorted`` key to sort albums.

:raw-html-m2r:`<a name="asdict">asdict()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a dictionary representation of the AlbumInfo object.

:raw-html-m2r:`<a name="importinfo">ImportInfo</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

PhotosDB.import_info returns a list of ImportInfo objects.  Each ImportInfo object represents an import session in the library.  PhotoInfo.import_info returns a single ImportInfo object representing the import session for the photo (or ``None`` if no associated import session).

:raw-html-m2r:`<a name="importinfo-uuid">uuid</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the universally unique identifier (uuid) of the import session.  This is how Photos keeps track of individual objects within the database.

:raw-html-m2r:`<a name="importphotos">photos</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a list of `PhotoInfo <#photoinfo>`__ objects representing each photo contained in the import session.

:raw-html-m2r:`<a name="creation-date">creation_date</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the creation date as a timezone aware datetime.datetime object of the import session.

:raw-html-m2r:`<a name="start-date">start_date</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the start date as a timezone aware datetime.datetime object for when the import session began.

:raw-html-m2r:`<a name="end-date">end_date</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the end date as a timezone aware datetime.datetime object for when the import session completed.

**Note**\ : On Photos <=4, ``start_date`` and ``end_date`` will be the same as ``creation_date``.

:raw-html-m2r:`<a name="asdict">asdict()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a dictionary representation of the import session.

:raw-html-m2r:`<a name="projectinfo">ProjectInfo</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

PhotosDB.projcet_info returns a list of ProjectInfo objects.  Each ProjectInfo object represents a project in the library.  PhotoInfo.project_info returns a list of ProjectInfo objects for each project the photo is contained in.

Projects (found under "My Projects" in Photos) are projects or creations such as cards, calendars, and slideshows created in Photos.  osxphotos provides only very basic information about projects and projects created with third party plugins may not accessible to osxphotos.

:raw-html-m2r:`<a name="projectinfo-uuid">uuid</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the universally unique identifier (uuid) of the project.  This is how Photos keeps track of individual objects within the database.

:raw-html-m2r:`<a name="title">title</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the title or name of the project.

:raw-html-m2r:`<a name="projectphotos">photos</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a list of `PhotoInfo <#photoinfo>`__ objects representing each photo contained in the project.

:raw-html-m2r:`<a name="creation-date">creation_date</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the creation date as a timezone aware datetime.datetime object of the project.

:raw-html-m2r:`<a name="asdict">asdict()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a dictionary representation of the ProjectInfo object.

:raw-html-m2r:`<a name="momentinfo">MomentInfo</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

PhotoInfo.moment_info return the MomentInfo object for the photo.  The MomentInfo object contains information about the photo's moment as assigned by Photos.  The MomentInfo object contains the following properties:

:raw-html-m2r:`<a name="pk">pk</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the primary key of the moment in the Photos database.

:raw-html-m2r:`<a name="location">location</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the location of the moment as a tuple of (latitude, longitude).

:raw-html-m2r:`<a name="title">title</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the title of the moment.

:raw-html-m2r:`<a name="subtitle">subtitle</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the subtitle of the moment.

:raw-html-m2r:`<a name="start-date">start_date</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the start date of the moment as a timezone aware datetime.datetime object.

:raw-html-m2r:`<a name="end-date">end_date</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the end date of the moment as a timezone aware datetime.datetime object.

:raw-html-m2r:`<a name="date">date</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the date of the moment as a timezone aware datetime.datetime object.

:raw-html-m2r:`<a name="modification-date">modification_date</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the modification date of the moment as a timezone aware datetime.datetime object.

:raw-html-m2r:`<a name="photos">photos</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a list of [PhotoInfo] objects representing the photos in the moment.

:raw-html-m2r:`<a name="asdict">asdict()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a dictionary representation of the moment.

:raw-html-m2r:`<a name="folderinfo">FolderInfo</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

PhotosDB.folder_info returns a list of FolderInfo objects representing the top level folders in the library.  Each FolderInfo object represents a single folder in the Photos library.

:raw-html-m2r:`<a name="folderinfo-uuid">uuid</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the universally unique identifier (uuid) of the folder.  This is how Photos keeps track of individual objects within the database.

:raw-html-m2r:`<a name="title">title</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the title or name of the folder.

:raw-html-m2r:`<a name="folderinfo-album-info">album_info</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a list of `AlbumInfo <#albuminfo>`__ objects representing each album contained in the folder.

:raw-html-m2r:`<a name="folderinfo-album-info-shared">album_info_shared</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a list of `AlbumInfo <#albuminfo>`__ objects for each shared album in the photos database.

**Note**\ : Only valid for Photos 5+; on Photos <= 4, prints warning and returns empty list.

:raw-html-m2r:`<a name="subfolders">subfolders</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a list of `FolderInfo <#folderinfo>`__ objects representing the sub-folders of the folder.

:raw-html-m2r:`<a name="parent">parent</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a `FolderInfo <#folderinfo>`__ object representing the folder's parent folder or ``None`` if album is not a in a folder.

:raw-html-m2r:`<a name="sort-order">sort_order</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns album sort order (as ``AlbumSortOrder`` enum).  On Photos <=4, always returns ``AlbumSortOrder.MANUAL``.

``AlbumSortOrder`` has following values:


* ``UNKNOWN``
* ``MANUAL``
* ``NEWEST_FIRST``
* ``OLDEST_FIRST``
* ``TITLE``

:raw-html-m2r:`<a name="photo-indexphoto">photo_index(photo)</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns index of photo in album (based on album sort order).

:raw-html-m2r:`<a name="folderinfo_library_list_order">library_list_order</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a tuple of ints indicating relative order that folder appears in the Photos sidebar. This can be used to sort the albums in the same order as they appear in Photos. The tuple for albums in nested folders include the relative order for each parent folder, starting with the top-most folder. This can be used directly as the ``sorted`` key to sort albums.

:raw-html-m2r:`<a name="asdict">asdict()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a dictionary representation of the FolderInfo object.

**Note**\ : FolderInfo and AlbumInfo objects effectively work as a linked list.  The children of a folder are contained in ``subfolders`` and ``album_info`` and the parent object of both ``AlbumInfo`` and ``FolderInfo`` is represented by ``parent``.  For example:

.. code-block:: pycon

   >>> import osxphotos
   >>> photosdb = osxphotos.PhotosDB()
   >>> photosdb.folder_info
   [<osxphotos.albuminfo.FolderInfo object at 0x10fcc0160>]
   >>> photosdb.folder_info[0].title
   'Folder1'
   >>> photosdb.folder_info[0].subfolders[1].title
   'SubFolder2'
   >>> photosdb.folder_info[0].subfolders[1].album_info[0].title
   'AlbumInFolder'
   >>> photosdb.folder_info[0].subfolders[1].album_info[0].parent.title
   'SubFolder2'
   >>> photosdb.folder_info[0].subfolders[1].album_info[0].parent.album_info[0].title
   'AlbumInFolder'

:raw-html-m2r:`<a name="placeinfo">PlaceInfo</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

`PhotoInfo.place <#place>`__ returns a PlaceInfo object if the photo contains valid reverse geolocation information.  PlaceInfo has the following properties.

**Note** For Photos versions <= 4, only ``name``\ , ``names``\ , and ``country_code`` properties are defined.  All others return ``None``.  This is because older versions of Photos do not store the more detailed reverse geolocation information.

:raw-html-m2r:`<a name="ishome">ishome</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns ``True`` if photo place is user's home address, otherwise ``False``.

:raw-html-m2r:`<a name="name">name</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the name of the local place as str.  This is what Photos displays in the Info window.  **Note** Photos 5 uses a different algorithm to determine the name than earlier versions which means the same Photo may have a different place name in Photos 4 and Photos 5. ``PhotoInfo.name`` will return the name Photos would have shown depending on the version of the library being processed.  In Photos 5, the place name is generally more detailed than in earlier versions of Photos.

For example, I have photo in my library that under Photos 4, has place name of "‎⁨Mayfair Shopping Centre⁩, ⁨Victoria⁩, ⁨Canada⁩" and under Photos 5 the same photo has place name of "Mayfair⁩, ⁨Vancouver Island⁩, ⁨Victoria⁩, ⁨British Columbia⁩, ⁨Canada⁩".

Returns ``None`` if photo does not contain a name.

:raw-html-m2r:`<a name="names">names</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a ``PlaceNames`` namedtuple with the following fields.  Each field is a list with zero or more values, sorted by area in ascending order.  E.g. ``names.area_of_interest`` could be ['Gulf Islands National Seashore', 'Santa Rosa Island'], ["Knott's Berry Farm"], or [] if ``area_of_interest`` not defined.  The value shown in Photos is the first value in the list. With the exception of ``body_of_water`` each of these field corresponds to an attribute of a `CLPlacemark <https://developer.apple.com/documentation/corelocation/clplacemark>`__ object.  **Note** The ``PlaceNames`` namedtuple contains reserved fields not listed below (see implementation for details), thus it should be referenced only by name (e.g. ``names.city``\ ) and not by index.


* ``country``\ ; the name of the country associated with the placemark.
* ``state_province``\ ; administrativeArea, The state or province associated with the placemark.
* ``sub_administrative_area``\ ; additional administrative area information for the placemark.
* ``city``\ ; locality; the city associated with the placemark.
* ``additional_city_info``\ ; subLocality, Additional city-level information for the placemark.
* ``ocean``\ ; the name of the ocean associated with the placemark.
* ``area_of_interest``\ ; areasOfInterest, The relevant areas of interest associated with the placemark.
* ``inland_water``\ ; the name of the inland water body associated with the placemark.
* ``region``\ ; the geographic region associated with the placemark.
* ``sub_throughfare``\ ; additional street-level information for the placemark.
* ``postal_code``\ ; the postal code associated with the placemark.
* ``street_address``\ ; throughfare, The street address associated with the placemark.
* ``body_of_water``\ ; in Photos 4, any body of water; in Photos 5 contains the union of ocean and inland_water

**Note**\ : In Photos <= 4.0, only the following fields are defined; all others are set to empty list:


* ``country``
* ``state_province``
* ``sub_administrative_area``
* ``city``
* ``additional_city_info``
* ``area_of_interest``
* ``body_of_water``

:raw-html-m2r:`<a name="country-code">country_code</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the country_code of place, for example "GB".  Returns ``None`` if PhotoInfo contains no country code.

:raw-html-m2r:`<a name="address-str">address_str</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the full postal address as a string if defined, otherwise ``None``.

For example: "2038 18th St NW, Washington, DC  20009, United States"

:raw-html-m2r:`<a name="address">address</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a ``PostalAddress`` namedtuple with details of the postal address containing the following fields:


* ``city``
* ``country``
* ``postal_code``
* ``state``
* ``street``
* ``sub_administrative_area``
* ``sub_locality``
* ``iso_country_code``

For example:

.. code-block:: pycon

   >>> photo.place.address
   PostalAddress(street='3700 Wailea Alanui Dr', sub_locality=None, city='Kihei', sub_administrative_area='Maui', state='HI', postal_code='96753', country='United States', iso_country_code='US')
   >>> photo.place.address.postal_code
   '96753'

:raw-html-m2r:`<a name="scoreinfo">ScoreInfo</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

`PhotoInfo.score <#score>`__ returns a ScoreInfo object that exposes the computed aesthetic scores for each photo (\ **Photos 5+ only**\ ).  I have not yet reverse engineered the meaning of each score.  The ``overall`` score seems to the most useful and appears to be a composite of the other scores.  The following score properties are currently available:

.. code-block:: python

   overall: float
   curation: float
   promotion: float
   highlight_visibility: float
   behavioral: float
   failure: float
   harmonious_color: float
   immersiveness: float
   interaction: float
   interesting_subject: float
   intrusive_object_presence: float
   lively_color: float
   low_light: float
   noise: float
   pleasant_camera_tilt: float
   pleasant_composition: float
   pleasant_lighting: float
   pleasant_pattern: float
   pleasant_perspective: float
   pleasant_post_processing: float
   pleasant_reflection: float
   pleasant_symmetry: float
   sharply_focused_subject: float
   tastefully_blurred: float
   well_chosen_subject: float
   well_framed_subject: float
   well_timed_shot: float

Example: find your "best" photo of food

.. code-block:: python

   >>> import osxphotos
   >>> photos = osxphotos.PhotosDB().photos()
   >>> best_food_photo = sorted([p for p in photos if "food" in p.labels_normalized], key=lambda p: p.score.overall, reverse=True)[0]

:raw-html-m2r:`<a name="searchinfo">SearchInfo</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

`PhotoInfo.search_info <#photosearchinfo>`__ and `PhotoInfo.search_info_normalized <#photosearchinfo-normalized>`__ return a SearchInfo object that exposes various metadata that Photos uses when searching for photos such as labels, associated holiday, etc. (\ **Photos 5+ only**\ ).

The following properties are available:

:raw-html-m2r:`<a name="searchinfo-labels">labels</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of labels applied to photo by Photos image categorization algorithms.

:raw-html-m2r:`<a name="place-names">place_names</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of place names associated with the photo.

:raw-html-m2r:`<a name="streets">streets</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of street names associated with the photo. (e.g. reverse geolocation of where the photo was taken)

:raw-html-m2r:`<a name="neighborhoods">neighborhoods</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of neighborhood names associated with the photo.

:raw-html-m2r:`<a name="locality-names">locality_names</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of locality names associated with the photo.

:raw-html-m2r:`<a name="city">city</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns str of city/town/municipality associated with the photo.

:raw-html-m2r:`<a name="state">state</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns str of state name associated with the photo.

:raw-html-m2r:`<a name="state-abbreviation">state_abbreviation</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns str of state abbreviation associated with the photo.

:raw-html-m2r:`<a name="country">country</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns str of country name associated with the photo.

:raw-html-m2r:`<a name="month">month</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns str of month name associated witht the photo (e.g. month in which the photo was taken)

:raw-html-m2r:`<a name="year">year</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns year associated with the photo.

:raw-html-m2r:`<a name="bodies-of-water">bodies_of_water</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of bodies of water associated with the photo.

:raw-html-m2r:`<a name="holidays">holidays</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of holiday names associated with the photo.

:raw-html-m2r:`<a name="activities">activities</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of activities associated with the photo.

:raw-html-m2r:`<a name="season">season</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns str of season name associated with the photo.

:raw-html-m2r:`<a name="venues">venues</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of venue names associated with the photo.

:raw-html-m2r:`<a name="venue-types">venue_types</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of venue types associated with the photoo.

:raw-html-m2r:`<a name="media-types">media_types</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of media types associated with the photo.

:raw-html-m2r:`<a name="searchinfo-detected-text">detected_text</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of text detected in the photo. (\ **Photos 8+ / macOS 13+ only**\ )

:raw-html-m2r:`<a name="searchinfo-text-found">text_found</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list containing "Text Found" if Photos detected text in the photo. (\ **Photos 8+ / macOS 13+ only**\ )

:raw-html-m2r:`<a name="searchinfo-camera">camera</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns str of camera name associated with the photo. (\ **Photos 8+ / macOS 13+ only**\ )

:raw-html-m2r:`<a name="searchinfo-source">source</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns str of app or source the photo came from, e.g. "Messages". (\ **Photos 8+ / macOS 13+ only**\ )

:raw-html-m2r:`<a name="searchinfo-times-of-day">times_of_day</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of times of day associated with the photo, e.g. "Morning", "Afternoon". (\ **Photos 8+ / macOS 13+ only**\ )

:raw-html-m2r:`<a name="searchinfo-week-part">week_part</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns str of part of the week, "Weekday" or "Weekend". (\ **Photos 8+ / macOS 13+ only**\ )

:raw-html-m2r:`<a name="searchinfo-day-of-week">day_of_week</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns str of day of the week, e.g. "Monday". (\ **macOS 27+ only**\ )

:raw-html-m2r:`<a name="searchinfo-home">home</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns "Home" if the photo was taken at the user's home, otherwise "".

:raw-html-m2r:`<a name="searchinfo-areas-of-interest">areas_of_interest</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of areas of interest associated with the photo, e.g. parks, airports, universities. (\ **Photos 8+ / macOS 13+ only**\ )

:raw-html-m2r:`<a name="searchinfo-country-code">country_code</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns str of country code associated with the photo, e.g. "US". (\ **Photos 8+ / macOS 13+ only**\ ; populated on macOS 27+, and possibly on some earlier versions)

:raw-html-m2r:`<a name="searchinfo-region">region</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns str of geographic region associated with the photo, e.g. "Northern America". (\ **Photos 8+ / macOS 13+ only**\ ; populated on macOS 27+, and possibly on some earlier versions)

:raw-html-m2r:`<a name="searchinfo-continent">continent</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns str of continent associated with the photo, e.g. "Americas". (\ **Photos 8+ / macOS 13+ only**\ ; populated on macOS 27+, and possibly on some earlier versions)

:raw-html-m2r:`<a name="searchinfo-events">events</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of event names associated with the photo, e.g. a sporting event or concert. (\ **Photos 8+ / macOS 13+ only**\ )

:raw-html-m2r:`<a name="searchinfo-event-performers">event_performers</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of performers or teams for events associated with the photo. (\ **Photos 8+ / macOS 13+ only**\ )

:raw-html-m2r:`<a name="searchinfo-event-types">event_types</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of event types associated with the photo, e.g. "Music", "American Football". (\ **Photos 8+ / macOS 13+ only**\ )

:raw-html-m2r:`<a name="searchinfo-pets">pets</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of names of pets in the photo. (\ **Photos 8+ / macOS 13+ only**\ )

:raw-html-m2r:`<a name="searchinfo-age-groups">age_groups</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of age groups of people in the photo, e.g. "Adult", "Child". (\ **macOS 27+ only**\ )

:raw-html-m2r:`<a name="searchinfo-landmarks">landmarks</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of landmarks in the photo, e.g. "Space Needle". (\ **Photos 8+ / macOS 13+ only**\ )

:raw-html-m2r:`<a name="searchinfo-sounds">sounds</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of sounds detected in a video or Live Photo, e.g. "Laughter", "Applause". (\ **Photos 8+ / macOS 13+ only**\ )

:raw-html-m2r:`<a name="searchinfo-human-actions">human_actions</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of human actions detected in the photo, e.g. "Dancing", "Swimming". (\ **Photos 8+ / macOS 13+ only**\ )

:raw-html-m2r:`<a name="searchinfo-document-types">document_types</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of document types associated with the photo, e.g. "Receipts", "Handwriting". (\ **Photos 8+ / macOS 13+ only**\ )

:raw-html-m2r:`<a name="searchinfo-trip">trip</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns "Trips" if Photos considers the photo part of a trip, otherwise "". (\ **Photos 8+ / macOS 13+ only**\ )

:raw-html-m2r:`<a name="searchinfo-photographic-style">photographic_style</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns str of photographic style of the photo, e.g. "Standard Style". (\ **macOS 27+ only**\ )

:raw-html-m2r:`<a name="searchinfo-file-type">file_type</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns str describing the file type, e.g. "HEIF Image". (\ **macOS 27+ only**\ )

:raw-html-m2r:`<a name="searchinfo-captured-by-me">captured_by_me</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns "Captured by Me" if the photo was captured by the user, otherwise "". (\ **macOS 27+ only**\ )

:raw-html-m2r:`<a name="searchinfo-id-document-types">id_document_types</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of identity document types detected in the photo, e.g. "Passport", "Driver’s License". Not included in ``all``. (\ **macOS 27+ only**\ )

:raw-html-m2r:`<a name="searchinfo-id-document-names">id_document_names</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of names read from identity documents in the photo. Not included in ``all``. (\ **macOS 27+ only**\ )

:raw-html-m2r:`<a name="all">all</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns all search_info properties as a single list of strings. Does not include ``source``\ , ``text_found``\ , ``id_document_types``\ , or ``id_document_names``.

:raw-html-m2r:`<a name="asdict">asdict()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns all associated search_info metadata as a dict.

:raw-html-m2r:`<a name="personinfo">PersonInfo</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

`PhotosDB.person_info <#photosdb-person-info>`__ and `PhotoInfo.person_info <#photoinfo-person-info>`__ return a list of PersonInfo objects represents persons in the database and in a photo, respectively.  The PersonInfo class has the following properties and methods.

:raw-html-m2r:`<a name="name">name</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the full name of the person represented in the photo. For example, "Maria Smith".

:raw-html-m2r:`<a name="display-name">display_name</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the display name of the person represented in the photo. For example, "Maria".

:raw-html-m2r:`<a name="personinfo-uuid">uuid</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the UUID of the person as stored in the Photos library database.

:raw-html-m2r:`<a name="keyphoto">keyphoto</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a PhotoInfo instance for the photo designated as the key photo for the person. This is the Photos uses to display the person's face thumbnail in Photos' "People" view.

:raw-html-m2r:`<a name="facecount">facecount</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a count of how many times this person appears in images in the database.

:raw-html-m2r:`<a name="personphotos">photos</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a list of PhotoInfo objects representing all photos the person appears in.

:raw-html-m2r:`<a name="person-face-info">face_info</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a list of `FaceInfo <#faceinfo>`__ objects associated with this person sorted by quality score. Highest quality face is result[0] and lowest quality face is result[n].

:raw-html-m2r:`<a name="personfavorite">favorite</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns True if Person has been marked as a favorite in Photos, otherwise False. Available on Photos 5+ only; on Photos <=4, returns False.

:raw-html-m2r:`<a name="personsortorder">sort_order</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns the sort order for the person in the Photos People view.  Available on Photos 5+ only; on Photos <= 4, returns None.

:raw-html-m2r:`<a name="json">json()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a json string representation of the PersonInfo instance.

:raw-html-m2r:`<a name="asdict">asdict()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a dictionary representation of the PersonInfo instance.

:raw-html-m2r:`<a name="faceinfo">FaceInfo</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

`PhotoInfo.face_info <#photoinfo-face-info>`__ return a list of FaceInfo objects representing detected faces in a photo.  The FaceInfo class has the following properties and methods.

:raw-html-m2r:`<a name="faceinfo-uuid">uuid</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

UUID of the face.

:raw-html-m2r:`<a name="faceinfo-name">name</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Full name of the person represented by the face or None if person hasn't been given a name in Photos.  This is a shortcut for ``FaceInfo.person_info.name``.

:raw-html-m2r:`<a name="asset-uuid">asset_uuid</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

UUID of the photo this face is associated with.

:raw-html-m2r:`<a name="faceinfo-person-info">person_info</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

`PersonInfo <#personinfo>`__ object associated with this face.

:raw-html-m2r:`<a name="faceinfo-photo">photo</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

`PhotoInfo <#photoinfo>`__ object representing the photo that contains this face.

:raw-html-m2r:`<a name="mwg-rs-area">mwg_rs_area</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns named tuple with following coordinates as used in Metdata Working Group (mwg) face regions in XMP files.


* ``x`` = ``stArea:x``
* ``y`` = ``stArea:y``
* ``h`` = ``stArea:h``
* ``w`` = ``stArea:w``

:raw-html-m2r:`<a name="mpri-reg-rect">mpri_reg_rect</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returnes named tuple with following coordinates as used in Microsoft Photo Region Rectangle (mpri) in XMP files.


* ``x`` = x coordinate of top left corner of rectangle
* ``y`` = y coordinate of top left corner of rectangle
* ``h`` = height of rectangle
* ``w`` = width of rectangle

:raw-html-m2r:`<a name="face-rect">face_rect()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of x, y coordinates as tuples ``[(x0, y0), (x1, y1)]`` representing the corners of rectangular region that contains the face.  Coordinates are in same format and `reference frame <https://pillow.readthedocs.io/en/stable/handbook/concepts.html#coordinate-system>`__ as used by `Pillow <https://pypi.org/project/Pillow/>`__ imaging library.  **Note**\ : face_rect() and all other properties/methods that return coordinates refer to the *current version* of the image. E.g. if the image has been edited (\ `PhotoInfo.hasadjustments <#hasadjustments>`__\ ), these refer to `PhotoInfo.path_edited <#path-edited>`__.  If the image has no adjustments, these coordinates refer to the original photo (\ `PhotoInfo.path <#path>`__\ ).

:raw-html-m2r:`<a name="center">center</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Coordinates as (x, y) tuple for the center of the detected face.

:raw-html-m2r:`<a name="size-pixels">size_pixels</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Diameter of detected face region in pixels.

:raw-html-m2r:`<a name="roll-pitch-yaw">roll_pitch_yaw()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Roll, pitch, and yaw of face region in radians.  Returns a tuple of (roll, pitch, yaw)

:raw-html-m2r:`<a name="roll">roll</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Roll of face region in radians.

:raw-html-m2r:`<a name="pitch">pitch</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Pitch of face region in radians.

**Note**\ : Only valid on Photos version <= 4, otherwise returns 0

:raw-html-m2r:`<a name="yaw">yaw</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Yaw of face region in radians.

**Note**\ : Only valid on Photos version <= 4, otherwise returns 0

Additional properties
~~~~~~~~~~~~~~~~~~~~~

The following additional properties are also available but are not yet fully documented.


* ``center_x``\ : x coordinate of center of face in Photos' internal reference frame
* ``center_y``\ : y coordinate of center of face in Photos' internal reference frame
* ``size``\ : size of face region in Photos' internal reference frame
* ``quality``\ : quality measure of detected face
* ``source_width``\ : width in pixels of photo
* ``source_height``\ : height in pixels of photo
* ``has_smile``\ :
* ``manual``\ :
* ``face_type``\ :
* ``age_type``\ :
* ``eye_makeup_type``\ :
* ``eye_state``\ :
* ``facial_hair_type``\ :
* ``gender_type``\ :
* ``glasses_type``\ :
* ``hair_color_type``\ :
* ``lip_makeup_type``\ :
* ``smile_type``\ :
* `detection_type`: type of detection: 1 for a person, 3 for a dog, 4 for a cat; Photos 7+ only, otherwise None
* ``is_pet``\ : True if the detection is a dog or cat; Photos 7+ only
* ``body_center_x``\ : x coordinate of center of body in Photos' internal reference frame; Photos 7+ only, otherwise None
* ``body_center_y``\ : y coordinate of center of body in Photos' internal reference frame; Photos 7+ only, otherwise None
* ``body_width``\ : width of body region in Photos' internal reference frame; Photos 7+ only, otherwise None
* ``body_height``\ : height of body region in Photos' internal reference frame; Photos 7+ only, otherwise None

**Note**\ : Photos stores many pet detections with a ``size`` of 0 and no face center; for these the body region is the only location of the pet in the photo.

:raw-html-m2r:`<a name="faceinfo-asdict">asdict()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a dictionary representation of the FaceInfo instance.

:raw-html-m2r:`<a name="faceinfo-json">json()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns a JSON representation of the FaceInfo instance.

:raw-html-m2r:`<a name="commentinfo">CommentInfo</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

`PhotoInfo.comments <#comments>`__ returns a list of CommentInfo objects for comments on shared photos. (Photos 5/MacOS 10.15+ only).  The list of CommentInfo objects will be sorted in ascending order by date comment was made.  CommentInfo contains the following fields:


* ``datetime``\ : ``datetime.datetime``\ , date/time comment was made
* ``user``\ : ``str``\ , name of user who made the comment
* ``ismine``\ : ``bool``\ , True if comment was made by person who owns the Photos library being operated on
* ``text``\ : ``str``\ , text of the actual comment

:raw-html-m2r:`<a name="likeinfo">LikeInfo</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

`PhotoInfo.likes <#likes>`__ returns a list of LikeInfo objects for "likes" on shared photos. (Photos 5/MacOS 10.15+ only).  The list of LikeInfo objects will be sorted in ascending order by date like was made.  LikeInfo contains the following fields:


* ``datetime``\ : ``datetime.datetime``\ , date/time like was made
* ``user``\ : ``str``\ , name of user who made the like
* ``ismine``\ : ``bool``\ , True if like was made by person who owns the Photos library being operated on

:raw-html-m2r:`<a name="adjustmentsinfo">AdjustmentsInfo</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

`PhotoInfo.adjustments <#adjustments>`__ returns an AdjustmentsInfo object, if the photo has adjustments, or ``None`` if the photo does not have adjusments.   AdjustmentsInfo has the following properties and methods:


* ``plist``\ : The adjustments plist file maintained by Photos as a dict.
* ``data``\ : The raw, undecoded adjustments info as binary blob.
* ``editor``\ : The editor bundle ID of the app which made the edits, e.g. ``com.apple.photos``.
* ``format_id``\ : The format identifier set by the app which made the edits, e.g. ``com.apple.photos``.
* ``base_version``\ : Version info set by the app which made the edits.
* ``format_version``\ : Version info set by the app which made the edits.
* ``timestamp``\ : Time stamp of the adjustment as a timezone-aware datetime.datetime object; None if no timestamp is set.
* ``adjustments``\ : a list of dicts containing information about the decoded adjustments to the photo or None if adjustments could not be decoded. AdjustmentsInfo can decode adjustments made by Photos but cannot decode adjustments made by external plugins or apps.
* ``adj_metadata``\ : a dict containing additional data about the photo decoded from the adjustment data.
* ``adj_orientation``\ : the EXIF orientation of the edited photo decoded from the adjustment metadata.
* ``adj_format_version``\ : version for adjustments format decoded from the adjustment data.
* ``adj_version_info``\ : version info for the application which made the adjustments to the photo decoded from the adjustments data.
* ``asdict()``\ : dict representation of the AdjustmentsInfo object; contains all properties with exception of ``plist``.

:raw-html-m2r:`<a name="phototables">PhotoTables</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

`PhotoInfo.tables <#tables>`__ returns a PhotoTables object that contains information about the tables in the Photos database that contain information about the photo.
The following properties are available:


* ``ZASSET``
* ``ZADDITIONALASSETATTRIBUTES``
* ``ZDETECTEDFACE``
* ``ZPERSON``

Each of these properties returns a ``Table`` object that provides access to the row(s) in the table that correspond to the photo.

The Table object has dynamically created properties that correspond to the associated column in the table and return a tuple of values for that column.

.. code-block:: pycon

   >>> photo.tables().ZADDITIONALASSETATTRIBUTES.ZTITLE
   ("St. James's Park",)

The Table object also provides a ``rows()`` method which returns a list a of tuples for the matching rows in the table
and a ``rows_dict()`` method which returns a list of dicts for the matching rows in the table.

.. code-block:: pycon


   >>> photo.tables().ZASSET.rows()
   [(6, 3, 35, 0, 0, 0, 0, 0, 0, None, None, None, None, None, 0, 0, 1, 0, 0, 0, 0, -100, 0, 1, 0, 1356, 0, 0, 0, 0, 0, 0, 0, 1, 6192599813128215, 1, 2814835671629878, 1, 0, 3, 0, 0, 5, 0, 0, 0, 0, 0, 0, 0, 2047, 7, None, 8, None, None, None, None, None, None, None, None, 3, 6, 6, 6, None, 6, 4, None, None, 8, 4, None, 2, None, 3, None, 3, None, None, 585926209.859624, 596906868.198932, 689981763.374756, None, None, None, 0.5, 561129492.501, 0.0, 596906868.198932, None, 0.03816793893129771, None, 51.50357167, -0.1318055, 689982854.802854, 0.6494140625, 0.0, 561129492.501, None, None, None, None, None, None, None, 'D', 'DC99FBDD-7A52-4100-A5BB-344131646C30.jpeg', None, 'sRGB IEC61966-2.1', 'public.jpeg', 'DC99FBDD-7A52-4100-A5BB-344131646C30', b'Ki\t@\x01\x00\x00\x00\td\tH\x01\x00\x00\x00\x93\\\tL\x01\x00\x00\x00\x1aK\x0c\x03\x0c\xa8q\x92\x00\x12C\x0c\x03\x0c"\r\x90\x00\x00<\x0c\x03\x08"\x19\x80\x00', b'\xca\xebV\tu\xc0I@/j\xf7\xab\x00\xdf\xc0\xbf\xcd\xcc\xcc\xcc\xcc\xcc\x04@\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00')]

   >>> photo.tables().ZASSET.rows_dict()
   [{'Z_PK': 6, 'Z_ENT': 3, 'Z_OPT': 35, 'ZACTIVELIBRARYSCOPEPARTICIPATIONSTATE': 0, 'ZAVALANCHEPICKTYPE': 0, 'ZBUNDLESCOPE': 0, 'ZCAMERAPROCESSINGADJUSTMENTSTATE': 0, 'ZCLOUDDELETESTATE': 0, 'ZCLOUDDOWNLOADREQUESTS': 0, 'ZCLOUDHASCOMMENTSBYME': None, 'ZCLOUDHASCOMMENTSCONVERSATION': None, 'ZCLOUDHASUNSEENCOMMENTS': None, 'ZCLOUDISDELETABLE': None, 'ZCLOUDISMYASSET': None, 'ZCLOUDLOCALSTATE': 0, 'ZCLOUDPLACEHOLDERKIND': 0, 'ZCOMPLETE': 1, 'ZDEFERREDPROCESSINGNEEDED': 0, 'ZDEPTHTYPE': 0, 'ZDERIVEDCAMERACAPTUREDEVICE': 0, 'ZDUPLICATEASSETVISIBILITYSTATE': 0, 'ZFACEAREAPOINTS': -100, 'ZFAVORITE': 0, 'ZHASADJUSTMENTS': 1, 'ZHDRTYPE': 0, 'ZHEIGHT': 1356, 'ZHIDDEN': 0, 'ZHIGHFRAMERATESTATE': 0, 'ZISMAGICCARPET': 0, 'ZKIND': 0, 'ZKINDSUBTYPE': 0, 'ZLIBRARYSCOPESHARESTATE': 0, 'ZMONOSKITYPE': 0, 'ZORIENTATION': 1, 'ZPACKEDACCEPTABLECROPRECT': 6192599813128215, 'ZPACKEDBADGEATTRIBUTES': 1, 'ZPACKEDPREFERREDCROPRECT': 2814835671629878, 'ZPLAYBACKSTYLE': 1, 'ZPLAYBACKVARIATION': 0, 'ZSAVEDASSETTYPE': 3, 'ZSEARCHINDEXREBUILDSTATE': 0, 'ZSYNDICATIONSTATE': 0, 'ZTHUMBNAILINDEX': 5, 'ZTRASHEDSTATE': 0, 'ZVIDEOCPDURATIONVALUE': 0, 'ZVIDEOCPVISIBILITYSTATE': 0, 'ZVIDEODEFERREDPROCESSINGNEEDED': 0, 'ZVIDEOKEYFRAMETIMESCALE': 0, 'ZVIDEOKEYFRAMEVALUE': 0, 'ZVISIBILITYSTATE': 0, 'ZWIDTH': 2047, 'ZADDITIONALATTRIBUTES': 7, 'ZCLOUDFEEDASSETSENTRY': None, 'ZCOMPUTEDATTRIBUTES': 8, 'ZCONVERSATION': None, 'ZDAYGROUPHIGHLIGHTBEINGASSETS': None, 'ZDAYGROUPHIGHLIGHTBEINGEXTENDEDASSETS': None, 'ZDAYGROUPHIGHLIGHTBEINGKEYASSETPRIVATE': None, 'ZDAYGROUPHIGHLIGHTBEINGKEYASSETSHARED': None, 'ZDAYGROUPHIGHLIGHTBEINGSUMMARYASSETS': None, 'ZDUPLICATEMETADATAMATCHINGALBUM': None, 'ZDUPLICATEPERCEPTUALMATCHINGALBUM': None, 'ZEXTENDEDATTRIBUTES': 3, 'ZHIGHLIGHTBEINGASSETS': 6, 'ZHIGHLIGHTBEINGEXTENDEDASSETS': 6, 'ZHIGHLIGHTBEINGKEYASSETPRIVATE': 6, 'ZHIGHLIGHTBEINGKEYASSETSHARED': None, 'ZHIGHLIGHTBEINGSUMMARYASSETS': 6, 'ZIMPORTSESSION': 4, 'ZLIBRARYSCOPE': None, 'ZMASTER': None, 'ZMEDIAANALYSISATTRIBUTES': 8, 'ZMOMENT': 4, 'ZMOMENTSHARE': None, 'ZMONTHHIGHLIGHTBEINGKEYASSETPRIVATE': 2, 'ZMONTHHIGHLIGHTBEINGKEYASSETSHARED': None, 'ZPHOTOANALYSISATTRIBUTES': 3, 'ZTRASHEDBYPARTICIPANT': None, 'ZYEARHIGHLIGHTBEINGKEYASSETPRIVATE': 3, 'ZYEARHIGHLIGHTBEINGKEYASSETSHARED': None, 'Z_FOK_CLOUDFEEDASSETSENTRY': None, 'ZADDEDDATE': 585926209.859624, 'ZADJUSTMENTTIMESTAMP': 596906868.198932, 'ZANALYSISSTATEMODIFICATIONDATE': 689981763.374756, 'ZCLOUDBATCHPUBLISHDATE': None, 'ZCLOUDLASTVIEWEDCOMMENTDATE': None, 'ZCLOUDSERVERPUBLISHDATE': None, 'ZCURATIONSCORE': 0.5, 'ZDATECREATED': 561129492.501, 'ZDURATION': 0.0, 'ZFACEADJUSTMENTVERSION': 596906868.198932, 'ZHDRGAIN': None, 'ZHIGHLIGHTVISIBILITYSCORE': 0.03816793893129771, 'ZLASTSHAREDDATE': None, 'ZLATITUDE': 51.50357167, 'ZLONGITUDE': -0.1318055, 'ZMODIFICATIONDATE': 689982854.802854, 'ZOVERALLAESTHETICSCORE': 0.6494140625, 'ZPROMOTIONSCORE': 0.0, 'ZSORTTOKEN': 561129492.501, 'ZTRASHEDDATE': None, 'ZAVALANCHEUUID': None, 'ZCLOUDASSETGUID': None, 'ZCLOUDBATCHID': None, 'ZCLOUDCOLLECTIONGUID': None, 'ZCLOUDOWNERHASHEDPERSONID': None, 'ZDELETEREASON': None, 'ZDIRECTORY': 'D', 'ZFILENAME': 'DC99FBDD-7A52-4100-A5BB-344131646C30.jpeg', 'ZMEDIAGROUPUUID': None, 'ZORIGINALCOLORSPACE': 'sRGB IEC61966-2.1', 'ZUNIFORMTYPEIDENTIFIER': 'public.jpeg', 'ZUUID': 'DC99FBDD-7A52-4100-A5BB-344131646C30', 'ZIMAGEREQUESTHINTS': b'Ki\t@\x01\x00\x00\x00\td\tH\x01\x00\x00\x00\x93\\\tL\x01\x00\x00\x00\x1aK\x0c\x03\x0c\xa8q\x92\x00\x12C\x0c\x03\x0c"\r\x90\x00\x00<\x0c\x03\x08"\x19\x80\x00', 'ZLOCATIONDATA': b'\xca\xebV\tu\xc0I@/j\xf7\xab\x00\xdf\xc0\xbf\xcd\xcc\xcc\xcc\xcc\xcc\x04@\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'}]

:raw-html-m2r:`<a name="raw-photos">Raw Photos</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Handling raw photos in ``osxphotos`` requires a bit of extra work.  Raw photos in Photos can be imported in two different ways: 1) a single raw photo with no associated JPEG image is imported 2) a raw+JPEG pair is imported -- two separate images with same file stem (e.g. ``IMG_0001.CR2`` and ``IMG_001.JPG``\ ) are imported.

The latter are treated by Photos as a single image.  By default, Photos will treat these as a JPEG image.  They are denoted in the Photos interface with a "J" icon superimposed on the image.  In Photos, the user can select "Use RAW as original" in which case the "J" icon changes to an "R" icon and all subsequent edits will use the raw image as the original. To further complicate this, different versions of Photos handle these differently in their internal logic.

``osxphotos`` attempts to simplify the handling of these raw+JPEG pairs by providing a set of attributes for accessing both the JPEG and the raw version.  For example, `PhotoInfo.has_raw <#has-raw>`__ will be True if the photo has an associated raw image but False otherwise and `PhotoInfo.path_raw <#path-raw>`__ provides the path to the associated raw image.  Reference the following table for the various attributes useful for dealing with raw images.  Given the different ways Photos deals with raw images I've struggled with how to represent these in a logical and consistent manner.  If you have suggestions for a better interface, please open an `issue <https://github.com/RhetTbull/osxphotos/issues>`__\ !

Raw-Related Attributes
~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - ``PhotoInfo`` attribute
     - ``IMG_0001.CR2`` imported without raw+JPEG pair
     - ``IMG_0001.CR2`` + ``IMG_0001.JPG`` raw+JPEG pair, JPEG is original
     - ``IMG_0001.CR2`` + ``IMG_0001.JPG`` raw+jpeg pair, raw is original
   * - `israw <#israw>`_
     - True
     - False
     - False
   * - `has_raw <#has-raw>`_
     - False
     - True
     - True
   * - `uti <#uti>`_
     - ``com.canon.cr2-raw-image``
     - ``public.jpeg``
     - ``public.jpeg``
   * - `uti_raw <#uti-raw>`_
     - None
     - ``com.canon.cr2-raw-image``
     - ``com.canon.cr2-raw-image``
   * - `raw_original <#raw-original>`_
     - False
     - False
     - True
   * - `path <#path>`_
     - ``/path/to/IMG_0001.CR2``
     - ``/path/to/IMG_0001.JPG``
     - ``/path/to/IMG_0001.JPG``
   * - `path_raw <#path-raw>`_
     - None
     - ``/path/to/IMG_0001.CR2``
     - ``/path/to/IMG_0001.CR2``


:raw-html-m2r:`<a name="Example">Example</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

To get the path of every raw photo, whether it's a single raw photo or a raw+JPEG pair, one could do something like this:

.. code-block:: pycon

   >>> import osxphotos
   >>> photosdb = osxphotos.PhotosDB()
   >>> photos = photosdb.photos()
   >>> all_raw = [p for p in photos if p.israw or p.has_raw]
   >>> for raw in all_raw:
   ...     path = raw.path if raw.israw else raw.path_raw
   ...     print(path)

:raw-html-m2r:`<a name="template-system">Template System</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^


.. raw:: html

   <!--[[[cog
   from osxphotos.phototemplate import get_template_help
   cog.out("\n"+get_template_help())
   ]]]-->




.. raw:: html

   <!-- Generated by cog: see phototemplate.cog.md -->



The templating system converts one or template statements, written in osxphotos metadata templating language, to one or more rendered values using information from the photo being processed.

In its simplest form, a template statement has the form: ``"{template_field}"``\ , for example ``"{title}"`` which would resolve to the title of the photo.

Template statements may contain one or more modifiers.  The full syntax is:

``"pretext{delim+template_field:subfield(field_arg)|filter[find,replace] conditional&combine_value?bool_value,default}posttext"``

Template statements are white-space sensitive meaning that white space (spaces, tabs) changes the meaning of the template statement.

``pretext`` and ``posttext`` are free form text.  For example, if a photo has title "My Photo Title" the template statement ``"The title of the photo is {title}"``\ , resolves to ``"The title of the photo is My Photo Title"``.  The ``pretext`` in this example is ``"The title if the photo is "`` and the template_field is ``{title}``.

``delim``\ : optional delimiter string to use when expanding multi-valued template values in-place

``+``\ : If present before template ``name``\ , expands the template in place.  If ``delim`` not provided, values are joined with no delimiter.

e.g. if Photo keywords are ``["foo","bar"]``\ :


* ``"{keyword}"`` renders to ``"foo", "bar"``
* ``"{,+keyword}"`` renders to: ``"foo,bar"``
* ``"{; +keyword}"`` renders to: ``"foo; bar"``
* ``"{+keyword}"`` renders to ``"foobar"``

``template_field``\ : The template field to resolve.  See `Template Substitutions <#template-substitutions>`__ for full list of template fields.

`:subfield`: Some templates have sub-fields, For example, `{exiftool:IPTC:Make}\ ``; the template_field is``\ exiftool\ ``and the sub-field is``\ IPTC:Make`.

``(field_arg)``\ : optional arguments to pass to the field; for example, with ``{folder_album}`` this is used to pass the path separator used for joining folders and albums when rendering the field (default is "/" for ``{folder_album}``\ ).

`|filter`: You may optionally append one or more filter commands to the end of the template field using the vertical pipe ('|') symbol.  Filters may be combined, separated by '|' as in: ``{keyword|capitalize|parens}``.

Valid filters are:


* ``lower``\ : Convert value to lower case, e.g. 'Value' => 'value'.
* ``upper``\ : Convert value to upper case, e.g. 'Value' => 'VALUE'.
* ``strip``\ : Strip whitespace from beginning/end of value, e.g. ' Value ' => 'Value'.
* ``titlecase``\ : Convert value to title case, e.g. 'my value' => 'My Value'.
* ``capitalize``\ : Capitalize first word of value and convert other words to lower case, e.g. 'MY VALUE' => 'My value'.
* ``braces``\ : Enclose value in curly braces, e.g. 'value => '{value}'.
* ``parens``\ : Enclose value in parentheses, e.g. 'value' => '(value')
* ``brackets``\ : Enclose value in brackets, e.g. 'value' => '[value]'
* ``shell_quote``\ : Quotes the value for safe usage in the shell, e.g. My file.jpeg => 'My file.jpeg'; only adds quotes if needed.
* `function`: Run custom python function to filter value; use in format 'function:/path/to/file.py::function_name'. See example at https://github.com/RhetTbull/osxphotos/blob/master/examples/template_filter.py
* ``split(x)``\ : Split value into a list of values using x as delimiter, e.g. 'value1;value2' => ['value1', 'value2'] if used with split(;).
* ``autosplit``\ : Automatically split delimited string into separate values; will split strings delimited by comma, semicolon, or space, e.g. 'value1,value2' => ['value1', 'value2'].
* `chop(x)`: Remove x characters off the end of value, e.g. chop(1): 'Value' => 'Valu'; when applied to a list, chops characters from each list value, e.g. chop(1): ['travel', 'beach']=> ['trave', 'beac'].
* `chomp(x)`: Remove x characters from the beginning of value, e.g. chomp(1): ['Value'] => ['alue']; when applied to a list, removes characters from each list value, e.g. chomp(1): ['travel', 'beach']=> ['ravel', 'each'].
* ``sort``\ : Sort list of values, e.g. ['c', 'b', 'a'] => ['a', 'b', 'c'].
* ``rsort``\ : Sort list of values in reverse order, e.g. ['a', 'b', 'c'] => ['c', 'b', 'a'].
* ``reverse``\ : Reverse order of values, e.g. ['a', 'b', 'c'] => ['c', 'b', 'a'].
* ``uniq``\ : Remove duplicate values, e.g. ['a', 'b', 'c', 'b', 'a'] => ['a', 'b', 'c'].
* `join(x)`: Join list of values with delimiter x, e.g. join(,): ['a', 'b', 'c'] => 'a,b,c'; the DELIM option functions similar to join(x) but with DELIM, the join happens before being passed to any filters.May optionally be used without an argument, that is 'join()' which joins values together with no delimiter. e.g. join(): ['a', 'b', 'c'] => 'abc'.
* `append(x)`: Append x to list of values, e.g. append(d): ['a', 'b', 'c'] => ['a', 'b', 'c', 'd'].
* `prepend(x)`: Prepend x to list of values, e.g. prepend(d): ['a', 'b', 'c'] => ['d', 'a', 'b', 'c'].
* `appends(x)`: Append s[tring] Append x to each value of list of values, e.g. appends(d): ['a', 'b', 'c'] => ['ad', 'bd', 'cd'].
* `prepends(x)`: Prepend s[tring] x to each value of list of values, e.g. prepends(d): ['a', 'b', 'c'] => ['da', 'db', 'dc'].
* `remove(x)`: Remove x from list of values, e.g. remove(b): ['a', 'b', 'c'] => ['a', 'c'].
* `slice(start:stop:step)`: Slice list using same semantics as Python's list slicing, e.g. slice(1:3): ['a', 'b', 'c', 'd'] => ['b', 'c']; slice(1:4:2): ['a', 'b', 'c', 'd'] => ['b', 'd']; slice(1:): ['a', 'b', 'c', 'd'] => ['b', 'c', 'd']; slice(:-1): ['a', 'b', 'c', 'd'] => ['a', 'b', 'c']; slice(::-1): ['a', 'b', 'c', 'd'] => ['d', 'c', 'b', 'a']. See also sslice().
* `sslice(start:stop:step)`: [s(tring) slice] Slice values in a list using same semantics as Python's string slicing, e.g. sslice(1:3):'abcd => 'bc'; sslice(1:4:2): 'abcd' => 'bd', etc. See also slice().
* ``filter(x)``\ : Filter list of values using predicate x; for example, '{folder_album|filter(contains Events)}' returns only folders/albums containing the word 'Events' in their path.
* ``path``\ : Convert values in list into pathlib objects for path manipulation; pathlib properties can be appended and chained. For example '{photo.original_filename|path.stem}' is functionally equivalent to '{original_name}' which doesn't include the extension.
* ``int``\ : Convert values in list to integer, e.g. 1.0 => 1. If value cannot be converted to integer, remove value from list. ['1.1', 'x'] => ['1']. See also float.
* ``float``\ : Convert values in list to floating point number, e.g. 1 => 1.0. If value cannot be converted to float, remove value from list. ['1', 'x'] => ['1.0']. See also int.

e.g. if Photo keywords are ``["FOO","bar"]``\ :


* ``"{keyword|lower}"`` renders to ``"foo", "bar"``
* ``"{keyword|upper}"`` renders to: ``"FOO", "BAR"``
* ``"{keyword|capitalize}"`` renders to: ``"Foo", "Bar"``
* ``"{keyword|lower|parens}"`` renders to: ``"(foo)", "(bar)"``

e.g. if Photo description is "my description":


* ``"{descr|titlecase}"`` renders to: ``"My Description"``

e.g. If Photo is in ``Album1`` in ``Folder1``\ :


* ``"{folder_album}"`` renders to ``["Folder1/Album1"]``
* ``"{folder_album(>)}"`` renders to ``["Folder1>Album1"]``
* ``"{folder_album()}"`` renders to ``["Folder1Album1"]``

`[find,replace]`: optional text replacement to perform on rendered template value.  For example, to replace "/" in an album name, you could use the template `"{album[/,-]}"`.  Multiple replacements can be made by appending "|" and adding another find|replace pair.  e.g. to replace both "/" and ":" in album name: ``"{album[/,-|:,-]}"``.  find/replace pairs are not limited to single characters.  The "|" character cannot be used in a find/replace pair.

`conditional`: optional conditional expression that is evaluated as boolean (True/False) for use with the `?bool_value` modifier.  Conditional expressions take the form '`not operator value`' where `not` is an optional modifier that negates the `operator`.  Note: the space before the conditional expression is required if you use a conditional expression.  Valid comparison operators are:


* ``contains``\ : template field contains value, similar to python's ``in``
* `matches`: template field contains exactly value, unlike `contains`: does not match partial matches
* ``startswith``\ : template field starts with value
* ``endswith``\ : template field ends with value
* ``<=``\ : template field is less than or equal to value
* ``>=``\ : template field is greater than or equal to value
* ``<``\ : template field is less than value
* ``>``\ : template field is greater than value
* ``==``\ : template field equals value
* ``!=``\ : template field does not equal value

The ``value`` part of the conditional expression is treated as a bare (unquoted) word/phrase.  Multiple values may be separated by '|' (the pipe symbol).  ``value`` is itself a template statement so you can use one or more template fields in ``value`` which will be resolved before the comparison occurs.

For example:


* ``{keyword matches Beach}`` resolves to True if 'Beach' is a keyword. It would not match keyword 'BeachDay'.
* ``{keyword contains Beach}`` resolves to True if any keyword contains the word 'Beach' so it would match both 'Beach' and 'BeachDay'.
* ``{photo.score.overall > 0.7}`` resolves to True if the photo's overall aesthetic score is greater than 0.7.
* ``{keyword|lower contains beach}`` uses the lower case filter to do case-insensitive matching to match any keyword that contains the word 'beach'.
* ``{keyword|lower not contains beach}`` uses the ``not`` modifier to negate the comparison so this resolves to True if there is no keyword that matches 'beach'.

Examples: to export photos that contain certain keywords with the ``osxphotos export`` command's ``--directory`` option:

``--directory "{keyword|lower matches travel|vacation?Travel-Photos,Not-Travel-Photos}"``

This exports any photo that has keywords 'travel' or 'vacation' into a directory 'Travel-Photos' and all other photos into directory 'Not-Travel-Photos'.

This can be used to rename files as well, for example:
``--filename "{favorite?Favorite-{original_name},{original_name}}"``

This renames any photo that is a favorite as 'Favorite-ImageName.jpg' (where 'ImageName.jpg' is the original name of the photo) and all other photos with the unmodified original name.

`&combine_value`: Template fields may be combined with another template statement to return multiple values. The combine_value is another template statement. For example, the template {created.year&{folder_album,}} would resolve to ["1999", "Vacation"] if the photo was created in 1999 and was in the album Vacation. Because the combine_value is a template statement, multiple templates may be combined together by nesting the combine operator: {template1&{template2&{template3,},},}. In this example, a null default value is used to prevent the default value from being combined if any of the nested templates does not resolve to a value

``?bool_value``\ : Template fields may be evaluated as boolean (True/False) by appending "?" after the field name (and following "(field_arg)" or "[find/replace]".  If a field is True (e.g. photo is HDR and field is ``"{hdr}"``\ ) or has any value, the value following the "?" will be used to render the template instead of the actual field value.  If the template field evaluates to False (e.g. in above example, photo is not HDR) or has no value (e.g. photo has no title and field is ``"{title}"``\ ) then the default value following a "," will be used.

e.g. if photo is an HDR image,


* ``"{hdr?ISHDR,NOTHDR}"`` renders to ``"ISHDR"``

and if it is not an HDR image,


* ``"{hdr?ISHDR,NOTHDR}"`` renders to ``"NOTHDR"``

``,default``\ : optional default value to use if the template name has no value.  This modifier is also used for the value if False for boolean-type fields (see above) as well as to hold a sub-template for values like ``{created.strftime}``.  If no default value provided, "_" is used.

e.g., if photo has no title set,


* ``"{title}"`` renders to "_"
* ``"{title,I have no title}"`` renders to ``"I have no title"``

Template fields such as ``created.strftime`` use the default value to pass the template to use for ``strftime``.

e.g., if photo date is 4 February 2020, 19:07:38,


* ``"{created.strftime,%Y-%m-%d-%H%M%S}"`` renders to ``"2020-02-04-190738"``

Some template fields such as ``"{media_type}"`` use the default value to allow customization of the output. For example, ``"{media_type}"`` resolves to the special media type of the photo such as ``panorama`` or ``selfie``.  You may use the default value to override these in form: ``"{media_type,video=vidéo;time_lapse=vidéo_accélérée}"``. In this example, if photo was a time_lapse photo, ``media_type`` would resolve to ``vidéo_accélérée`` instead of ``time_lapse``.

Either or both bool_value or default (False value) may be empty which would result in empty string ``""`` when rendered.

If you want to include "{" or "}" in the output, use "{openbrace}" or "{closebrace}" template substitution.

e.g. ``"{created.year}/{openbrace}{title}{closebrace}"`` would result in ``"2020/{Photo Title}"``.

**Variables**

You can define variables for later use in the template string using the format ``{var:NAME,VALUE}`` where ``VALUE`` is a template statement.  Variables may then be referenced using the format ``%NAME``. For example: ``{var:foo,bar}`` defines the variable ``%foo`` to have value ``bar``. This can be useful if you want to re-use a complex template value in multiple places within your template string or for allowing the use of characters that would otherwise be prohibited in a template string. For example, the "pipe" (\ ``|``\ ) character is not allowed in a find/replace pair but you can get around this limitation like so: ``{var:pipe,{pipe}}{title[-,%pipe]}`` which replaces the ``-`` character with ``|`` (the value of ``%pipe``\ ).

Another use case for variables is filtering combined template values. For example, using the ``&combine_value`` mechanism to combine two template values that might result in duplicate values, you could do the following: ``{var:myvar,{template1&{template2,},}}{%myvar|uniq}`` which allows the use of the uniq filter against the combined template values.

Variables can also be referenced as fields in the template string, for example: ``{var:year,{created.year}}{original_name}-{%year}``. In some cases, use of variables can make your template string more readable.  Variables can be used as template fields, as values for filters, as values for conditional operations, or as default values.  When used as a conditional value or default value, variables should be treated like any other field and enclosed in braces as conditional and default values are evaluated as template strings. For example: ``{var:name,Katie}{person contains {%name}?{%name},Not-{%name}}``.

If you need to use a ``%`` (percent sign character), you can escape the percent sign by using ``%%``.  You can also use the ``{percent}`` template field where a template field is required. For example:

``{title[:,%%]}`` replaces the ``:`` with ``%`` and ``{title contains Foo?{title}{percent},{title}}`` adds ``%`` to the  title if it contains ``Foo``.
:raw-html-m2r:`<!--[[[end]]] -->`

The following template field substitutions are availabe for use the templating system.


.. raw:: html

   <!--[[[cog
   from osxphotos.phototemplate import get_template_field_table
   cog.out("\n"+get_template_field_table()+"\n")
   ]]]-->



.. list-table::
   :header-rows: 1

   * - Field
     - Description
   * - {name}
     - Current filename of the photo
   * - {original_name}
     - Photo's original filename when imported to Photos
   * - {title}
     - Title of the photo
   * - {descr}
     - Description (caption) of the photo; alias for {caption}
   * - {caption}
     - Description (caption) of the photo; alias for {descr}
   * - {media_type}
     - Special media type resolved in this precedence: selfie, time_lapse, panorama, slow_mo, screenshot, screen_recording, portrait, live_photo, burst, photo, video. Defaults to 'photo' or 'video' if no special type. Customize one or more media types using format: '{media_type,video=vidéo;time_lapse=vidéo_accélérée}'
   * - {photo_or_video}
     - 'photo' or 'video' depending on what type the image is. To customize, use default value as in '{photo_or_video,photo=fotos;video=videos}'
   * - {hdr}
     - Photo is HDR?; True/False value, use in format '{hdr?VALUE_IF_TRUE,VALUE_IF_FALSE}'
   * - {edited}
     - True if photo has been edited (has adjustments), otherwise False; use in format '{edited?VALUE_IF_TRUE,VALUE_IF_FALSE}'
   * - {edited_version}
     - True if template is being rendered for the edited version of a photo, otherwise False.
   * - {favorite}
     - Photo has been marked as favorite?; True/False value, use in format '{favorite?VALUE_IF_TRUE,VALUE_IF_FALSE}'
   * - {rating}
     - Star rating of the photo as a number from 1 to 5; returns no value if the photo is unrated. Star ratings require Photos on macOS 27 or later. To test whether a photo is rated, use format '{rating?VALUE_IF_TRUE,VALUE_IF_FALSE}'; to test for a minimum rating, use format '{rating >= 4?VALUE_IF_TRUE,VALUE_IF_FALSE}'
   * - {burst}
     - If photo is a burst photo, returns the stem of the burst's key photo, e.g. 'IMG_1234', otherwise returns no value.
   * - {created}
     - Photo's creation date in ISO format, e.g. '2020-03-22'
   * - {created.date}
     - Photo's creation date in ISO format, e.g. '2020-03-22'
   * - {created.year}
     - 4-digit year of photo creation time
   * - {created.yy}
     - 2-digit year of photo creation time
   * - {created.mm}
     - 2-digit month of the photo creation time (zero padded)
   * - {created.month}
     - Month name in user's locale of the photo creation time
   * - {created.mon}
     - Month abbreviation in the user's locale of the photo creation time
   * - {created.dd}
     - 2-digit day of the month (zero padded) of photo creation time
   * - {created.dow}
     - Day of week in user's locale of the photo creation time
   * - {created.doy}
     - 3-digit day of year (e.g Julian day) of photo creation time, starting from 1 (zero padded)
   * - {created.hour}
     - 2-digit hour of the photo creation time
   * - {created.min}
     - 2-digit minute of the photo creation time
   * - {created.sec}
     - 2-digit second of the photo creation time
   * - {created.strftime}
     - Apply strftime template to file creation date/time. Should be used in form {created.strftime,TEMPLATE} where TEMPLATE is a valid strftime template, e.g. {created.strftime,%Y-%U} would result in year-week number of year: '2020-23'. If used with no template will return null value. See https://strftime.org/ for help on strftime templates.
   * - {modified}
     - Photo's modification date in ISO format, e.g. '2020-03-22'; uses creation date if photo is not modified
   * - {modified.date}
     - Photo's modification date in ISO format, e.g. '2020-03-22'; uses creation date if photo is not modified
   * - {modified.year}
     - 4-digit year of photo modification time; uses creation date if photo is not modified
   * - {modified.yy}
     - 2-digit year of photo modification time; uses creation date if photo is not modified
   * - {modified.mm}
     - 2-digit month of the photo modification time (zero padded); uses creation date if photo is not modified
   * - {modified.month}
     - Month name in user's locale of the photo modification time; uses creation date if photo is not modified
   * - {modified.mon}
     - Month abbreviation in the user's locale of the photo modification time; uses creation date if photo is not modified
   * - {modified.dd}
     - 2-digit day of the month (zero padded) of the photo modification time; uses creation date if photo is not modified
   * - {modified.dow}
     - Day of week in user's locale of the photo modification time; uses creation date if photo is not modified
   * - {modified.doy}
     - 3-digit day of year (e.g Julian day) of photo modification time, starting from 1 (zero padded); uses creation date if photo is not modified
   * - {modified.hour}
     - 2-digit hour of the photo modification time; uses creation date if photo is not modified
   * - {modified.min}
     - 2-digit minute of the photo modification time; uses creation date if photo is not modified
   * - {modified.sec}
     - 2-digit second of the photo modification time; uses creation date if photo is not modified
   * - {modified.strftime}
     - Apply strftime template to file modification date/time. Should be used in form {modified.strftime,TEMPLATE} where TEMPLATE is a valid strftime template, e.g. {modified.strftime,%Y-%U} would result in year-week number of year: '2020-23'. If used with no template will return null value. Uses creation date if photo is not modified. See https://strftime.org/ for help on strftime templates.
   * - {today}
     - Current date in iso format, e.g. '2020-03-22'
   * - {today.date}
     - Current date in iso format, e.g. '2020-03-22'
   * - {today.year}
     - 4-digit year of current date
   * - {today.yy}
     - 2-digit year of current date
   * - {today.mm}
     - 2-digit month of the current date (zero padded)
   * - {today.month}
     - Month name in user's locale of the current date
   * - {today.mon}
     - Month abbreviation in the user's locale of the current date
   * - {today.dd}
     - 2-digit day of the month (zero padded) of current date
   * - {today.dow}
     - Day of week in user's locale of the current date
   * - {today.doy}
     - 3-digit day of year (e.g Julian day) of current date, starting from 1 (zero padded)
   * - {today.hour}
     - 2-digit hour of the current date
   * - {today.min}
     - 2-digit minute of the current date
   * - {today.sec}
     - 2-digit second of the current date
   * - {today.strftime}
     - Apply strftime template to current date/time. Should be used in form {today.strftime,TEMPLATE} where TEMPLATE is a valid strftime template, e.g. {today.strftime,%Y-%U} would result in year-week number of year: '2020-23'. If used with no template will return null value. See https://strftime.org/ for help on strftime templates.
   * - {place.name}
     - Place name from the photo's reverse geolocation data, as displayed in Photos
   * - {place.country_code}
     - The ISO country code from the photo's reverse geolocation data
   * - {place.name.country}
     - Country name from the photo's reverse geolocation data
   * - {place.name.state_province}
     - State or province name from the photo's reverse geolocation data
   * - {place.name.city}
     - City or locality name from the photo's reverse geolocation data
   * - {place.name.area_of_interest}
     - Area of interest name (e.g. landmark or public place) from the photo's reverse geolocation data
   * - {place.address}
     - Postal address from the photo's reverse geolocation data, e.g. '2007 18th St NW, Washington, DC 20009, United States'
   * - {place.address.street}
     - Street part of the postal address, e.g. '2007 18th St NW'
   * - {place.address.city}
     - City part of the postal address, e.g. 'Washington'
   * - {place.address.state_province}
     - State/province part of the postal address, e.g. 'DC'
   * - {place.address.postal_code}
     - Postal code part of the postal address, e.g. '20009'
   * - {place.address.country}
     - Country name of the postal address, e.g. 'United States'
   * - {place.address.country_code}
     - ISO country code of the postal address, e.g. 'US'
   * - {searchinfo.season}
     - Season of the year associated with a photo, e.g. 'Summer'; (Photos 5+ only, applied automatically by Photos' image categorization algorithms).
   * - {exif.camera_make}
     - Camera make from original photo's EXIF information as imported by Photos, e.g. 'Apple'
   * - {exif.camera_model}
     - Camera model from original photo's EXIF information as imported by Photos, e.g. 'iPhone 6s'
   * - {exif.lens_model}
     - Lens model from original photo's EXIF information as imported by Photos, e.g. 'iPhone 6s back camera 4.15mm f/2.2'
   * - {imported_by.name}
     - Display name of the app that imported the photo, e.g. 'Photos', 'Camera', Messages'; may be null
   * - {imported_by.id}
     - Bundle ID of the app that imported the photo, e.g. 'com.apple.Photos', 'com.apple.camera', 'com.apple.MobileSMS'; may be null
   * - {moment}
     - The moment title of the photo
   * - {uuid}
     - Photo's internal universally unique identifier (UUID) for the photo, a 36-character string unique to the photo, e.g. '128FB4C6-0B16-4E7D-9108-FB2E90DA1546'
   * - {shortuuid}
     - A shorter representation of photo's internal universally unique identifier (UUID) for the photo, a 22-character string unique to the photo, e.g. 'JYsxugP9UjetmCbBCHXcmu'
   * - {id}
     - A unique number for the photo based on its primary key in the Photos database. A sequential integer, e.g. 1, 2, 3...etc.  Each asset associated with a photo (e.g. an image and Live Photo preview) will share the same id. May be formatted using a python string format code. For example, to format as a 5-digit integer and pad with zeros, use '{id:05d}' which results in 00001, 00002, 00003...etc.
   * - {counter}
     - A sequential counter, starting at 0, that increments each time it is evaluated.To start counting at a value other than 0, append append '(starting_value)' to the field name.For example, to start counting at 1 instead of 0: '{counter(1)}'.May be formatted using a python string format code.For example, to format as a 5-digit integer and pad with zeros, use '{counter:05d(1)}'which results in 00001, 00002, 00003...etc.You may also specify a stop value which causes the counter to reset to the starting valuewhen the stop value is reached and a step size which causes the counter to increment bythe specified value instead of 1. Use the format '{counter(start,stop,step)}' where start,stop, and step are integers. For example, to count from 1 to 10 by 2, use '{counter(1,11,2)}'.Note that the counter stops counting when the stop value is reached and does not return thestop value. Start, stop, and step are optional and may be omitted. For example, to countfrom 0 by 2s, use '{counter(,,2)}'.You may create an arbitrary number of counters by appending a unique name to the field namepreceded by a period: '{counter.a}', '{counter.b}', etc. Each counter will have its own stateand will start at 0 and increment by 1 unless otherwise specified. Note: {counter} is not suitable for use with 'export' and '--update' as the counter associated with a photo may change between export sessions. See also {id}.
   * - {album_seq}
     - An integer, starting at 0, indicating the photo's index (sequence) in the containing album. Only valid when used in a '--filename' template and only when '{album}' or '{folder_album}' is used in the '--directory' template. For example '--directory "{folder_album}" --filename "{album\ *seq}*\ {original_name}"'. To start counting at a value other than 0, append append '(starting_value)' to the field name.  For example, to start counting at 1 instead of 0: '{album_seq(1)}'. May be formatted using a python string format code. For example, to format as a 5-digit integer and pad with zeros, use '{album_seq:05d}' which results in 00000, 00001, 00002...etc. To format while also using a starting value: '{album_seq:05d(1)}' which results in 0001, 00002...etc.This may result in incorrect sequences if you have duplicate albums with the same name; see also '{folder_album_seq}'.
   * - {folder_album_seq}
     - An integer, starting at 0, indicating the photo's index (sequence) in the containing album and folder path. Only valid when used in a '--filename' template and only when '{folder_album}' is used in the '--directory' template. For example '--directory "{folder_album}" --filename "{folder_album\ *seq}*\ {original_name}"'. To start counting at a value other than 0, append '(starting_value)' to the field name. For example, to start counting at 1 instead of 0: '{folder_album_seq(1)}' May be formatted using a python string format code. For example, to format as a 5-digit integer and pad with zeros, use '{folder_album_seq:05d}' which results in 00000, 00001, 00002...etc. To format while also using a starting value: '{folder_album_seq:05d(1)}' which results in 0001, 00002...etc.This may result in incorrect sequences if you have duplicate albums with the same name in the same folder; see also '{album_seq}'.
   * - {comma}
     - A comma: ','
   * - {semicolon}
     - A semicolon: ';'
   * - {questionmark}
     - A question mark: '?'
   * - {pipe}
     - A vertical pipe: '|'
   * - {percent}
     - A percent sign: '%'
   * - {ampersand}
     - an ampersand symbol: '&'
   * - {openbrace}
     - An open brace: '{'
   * - {closebrace}
     - A close brace: '}'
   * - {openparens}
     - An open parentheses: '('
   * - {closeparens}
     - A close parentheses: ')'
   * - {openbracket}
     - An open bracket: '['
   * - {closebracket}
     - A close bracket: ']'
   * - {newline}
     - A newline: '\n'
   * - {lf}
     - A line feed: '\n', alias for {newline}
   * - {cr}
     - A carriage return: '\r'
   * - {crlf}
     - A carriage return + line feed: '\r\n'
   * - {tab}
     - :A tab: '\t'
   * - {osxphotos_version}
     - The osxphotos version, e.g. '0.78.4'
   * - {osxphotos_cmd_line}
     - The full command line used to run osxphotos
   * - {album}
     - Album(s) photo is contained in
   * - {folder_album}
     - Folder path + album photo is contained in. e.g. 'Folder/Subfolder/Album' or just 'Album' if no enclosing folder
   * - {project}
     - Project(s) photo is contained in (such as greeting cards, calendars, slideshows)
   * - {album_project}
     - Album(s) and project(s) photo is contained in; treats projects as regular albums
   * - {folder_album_project}
     - Folder path + album (includes projects as albums) photo is contained in. e.g. 'Folder/Subfolder/Album' or just 'Album' if no enclosing folder
   * - {keyword}
     - Keyword(s) assigned to photo
   * - {person}
     - Person(s) / face(s) in a photo
   * - {label}
     - Image categorization label associated with a photo (Photos 5+ only). Labels are added automatically by Photos using machine learning algorithms to categorize images. These are not the same as {keyword} which refers to the user-defined keywords/tags applied in Photos.
   * - {label_normalized}
     - All lower case version of 'label' (Photos 5+ only)
   * - {comment}
     - Comment(s) on shared Photos; format is 'Person name: comment text' (Photos 5+ only)
   * - {exiftool}
     - Format: '{exiftool:GROUP:TAGNAME}'; use exiftool (https://exiftool.org) to extract metadata, in form GROUP:TAGNAME, from image.  E.g. '{exiftool:EXIF:Make}' to get camera make, or {exiftool:IPTC:Keywords} to extract keywords. See https://exiftool.org/TagNames/ for list of valid tag names.  You must specify group (e.g. EXIF, IPTC, etc) as used in 'exiftool -G'. exiftool must be installed in the path to use this template.
   * - {searchinfo.holiday}
     - Holiday names associated with a photo, e.g. 'Christmas Day'; (Photos 5+ only, applied automatically by Photos' image categorization algorithms).
   * - {searchinfo.activity}
     - Activities associated with a photo, e.g. 'Sporting Event'; (Photos 5+ only, applied automatically by Photos' image categorization algorithms).
   * - {searchinfo.venue}
     - Venues associated with a photo, e.g. name of restaurant; (Photos 5+ only, applied automatically by Photos' image categorization algorithms).
   * - {searchinfo.venue_type}
     - Venue types associated with a photo, e.g. 'Restaurant'; (Photos 5+ only, applied automatically by Photos' image categorization algorithms).
   * - {photo}
     - Provides direct access to the PhotoInfo object for the photo. Must be used in format '{photo.property}' where 'property' represents a PhotoInfo property. For example: '{photo.favorite}' is the same as '{favorite}' and '{photo.place.name}' is the same as '{place.name}'. '{photo}' provides access to properties that are not available as separate template fields but it assumes some knowledge of the underlying PhotoInfo class.  See https://rhettbull.github.io/osxphotos/ for additional documentation on the PhotoInfo class.
   * - {detected_text}
     - List of text strings found in the image after performing text detection. Using '{detected_text}' will cause osxphotos to perform text detection on your photos using the built-in macOS text detection algorithms which will slow down your export. The results for each photo will be cached in the export database so that future exports with '--update' do not need to reprocess each photo. You may pass a confidence threshold value between 0.0 and 1.0 after a colon as in '{detected_text:0.5}'; The default confidence threshold is 0.75. '{detected_text}' works only on macOS Catalina (10.15) or later. Note: this feature is not the same thing as Live Text in macOS Monterey, which osxphotos does not yet support.
   * - {shell_quote}
     - Use in form '{shell_quote,TEMPLATE}'; quotes the rendered TEMPLATE value(s) for safe usage in the shell, e.g. My file.jpeg => 'My file.jpeg'; only adds quotes if needed.
   * - {strip}
     - Use in form '{strip,TEMPLATE}'; strips whitespace from begining and end of rendered TEMPLATE value(s).
   * - {format}
     - Use in form '{format:TYPE:FORMAT,TEMPLATE}'; converts TEMPLATE value to TYPE then formats the value using Python string formatting codes specified by FORMAT; TYPE is one of: 'int', 'float', or 'str'. For example, '{format:float:.1f,{exiftool:EXIF:FocalLength}}' will format focal length to 1 decimal place (e.g. '100.0').
   * - {function}
     - Execute a python function from an external file and use return value as template substitution. Use in format: {function:file.py::function_name} where 'file.py' is the path/name of the python file and 'function_name' is the name of the function to call. The file name may also be url to a python file, e.g. '{function:https://raw.githubusercontent.com/RhetTbull/osxphotos/main/examples/template_function.py::example}'. The function will be passed the PhotoInfo object for the photo. See https://github.com/RhetTbull/osxphotos/blob/master/examples/template_function.py for an example of how to implement a template function.



.. raw:: html

   <!--[[[end]]] -->



:raw-html-m2r:`<a name="exiftool">ExifTool</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

osxphotos includes its own ``exiftool`` library that can be accessed via ``osxphotos.exiftool``\ :

.. code-block:: python

   >>> from osxphotos.exiftool import ExifTool
   >>> exiftool = ExifTool("/Users/rhet/Downloads/test.jpeg")
   >>> exifdict = exiftool.asdict()
   >>> exifdict["EXIF:Make"]
   'Canon'
   >>> exiftool.setvalue("IPTC:Keywords","Keyword1")
   True
   >>> exiftool.asdict()["IPTC:Keywords"]
   'Keyword1'
   >>> exiftool.addvalues("IPTC:Keywords","Keyword2","Keyword3")
   True
   >>> exiftool.asdict()["IPTC:Keywords"]
   ['Keyword1', 'Keyword2', 'Keyword3']

``ExifTool(filepath, exiftool=None, large_file_support=True)``


* ``filepath``\ : str, path to photo
* ``exiftool``\ : str, optional path to ``exiftool``\ ; if not provided, will look for ``exiftool`` in the system path
* ``large_file_support``\ : bool, if True, enables large file support in exiftool (\ ``-api largefilesupport=1``\ )

ExifTool methods
~~~~~~~~~~~~~~~~


* `asdict(tag_groups=True)`: returns all EXIF metadata found in the file as a dictionary in following form (Note: this shows just a subset of available metadata).  See `exiftool <https://exiftool.org/>`__ documentation to understand which metadata keys are available. If ``tag_groups`` is True (default) dict keys are in form "GROUP:TAG", e.g. "IPTC:Keywords". If ``tag_groups`` is False, dict keys do not have group names, e.g. "Keywords".

.. code-block:: python

   {
       "Composite:Aperture": 2.2,
       "Composite:GPSPosition": "-34.9188916666667 138.596861111111",
       "Composite:ImageSize": "2754 2754",
       "EXIF:CreateDate": "2017:06:20 17:18:56",
       "EXIF:LensMake": "Apple",
       "EXIF:LensModel": "iPhone 6s back camera 4.15mm f/2.2",
       "EXIF:Make": "Apple",
       "XMP:Title": "Elder Park",
   }


* 
  ``json()``\ : returns same information as ``asdict()`` but as a serialized JSON string.

* 
  `setvalue(tag, value)`: write to the EXIF data in the photo file. To delete a tag, use setvalue with value = `None`. For example:

.. code-block:: python

   photo.exiftool.setvalue("XMP:Title", "Title of photo")


* `addvalues(tag, *values)`: Add one or more value(s) to tag.  For a tag that accepts multiple values, like "IPTC:Keywords", this will add the values as additional list values.  However, for tags which are not usually lists, such as "EXIF:ISO" this will literally add the new value to the old value which is probably not the desired effect.  Be sure you understand the behavior of the individual tag before using this. For example:

.. code-block:: python

   photo.exiftool.addvalues("IPTC:Keywords", "vacation", "beach")

osxphotos.exiftool also provides an ``ExifToolCaching`` class which caches all metadata after the first call to ``exiftool``. This can significantly speed up repeated access to the metadata but should only be used if you do not intend to modify the file's metadata.

`\ ``PhotoInfo.exiftool`` <#photoinfo-exiftool>`__ returns an ``ExifToolCaching`` instance for the original image in the Photos library.

Implementation Note
~~~~~~~~~~~~~~~~~~~

``ExifTool()`` runs ``exiftool`` as a subprocess using the ``-stay_open True`` flag to keep the process running in the background.  The subprocess will be cleaned up when your main script terminates.  ``ExifTool()`` uses a singleton pattern to ensure that only one instance of ``exiftool`` is created.  Multiple instances of ``ExifTool()`` will all use the same ``exiftool`` subprocess.

:raw-html-m2r:`<a name="photoexporter">PhotoExporter</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

`PhotoInfo.export() <#photoinfo-export>`__ provides a simple method to export a photo.  This method actually calls ``PhotoExporter.export()`` to do the export.  ``PhotoExporter`` provides many more options to configure the export and report results and this is what the osxphotos command line export tools uses.

:raw-html-m2r:`<a name="photoexporter-export">export(dest, filename=None, options: Optional[ExportOptions]=None) -> ExportResults</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Export a photo.

Args:


* dest: must be valid destination path or exception raised
* filename: (optional): name of exported picture; if not provided, will use current filename
* options (ExportOptions): optional ExportOptions instance

Returns: ExportResults instance

*Note*\ : to use dry run mode, you must set options.dry_run=True and also pass in memory version of export_db, and no-op fileutil (e.g. ``ExportDBInMemory`` and ``FileUtilNoOp``\ ) in options.export_db and options.fileutil respectively.

:raw-html-m2r:`<a name="ExportOptions">ExportOptions</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Options class for exporting photos with ``export``

Attributes:


* convert_to_jpeg (bool): if True, converts non-jpeg images to jpeg
* description_template (str): optional template string that will be rendered for use as photo description
* download_missing: (bool, default=False): if True will attempt to export photo via applescript interaction with Photos if missing (see also use_photokit, use_photos_export)
* dry_run: (bool, default=False): set to True to run in "dry run" mode
* edited: (bool, default=False): if True will export the edited version of the photo otherwise exports the original version
* exiftool_flags (list of str): optional list of flags to pass to exiftool when using exiftool option, e.g ["-m", "-F"]
* exiftool: (bool, default = False): if True, will use exiftool to write metadata to export file
* export_as_hardlink: (bool, default=False): if True, will hardlink files instead of copying them
* export_db: (ExportDB): instance of a class that conforms to ExportDB with methods for getting/setting data related to exported files to compare update state
* fileutil: (FileUtilABC): class that conforms to FileUtilABC with various file utilities
* ignore_date_modified (bool): for use with sidecar and exiftool; if True, sets EXIF:ModifyDate to EXIF:DateTimeOriginal even if date_modified is set
* ignore_signature (bool, default=False): ignore file signature when used with update (look only at filename)
* increment (bool, default=True): if True, will increment file name until a non-existant name is found if overwrite=False and increment=False, export will fail if destination file already exists
* jpeg_ext (str): if set, will use this value for extension on jpegs converted to jpeg with convert_to_jpeg; if not set, uses jpeg; do not include the leading "."
* jpeg_quality (float in range 0.0 <= jpeg_quality <= 1.0): a value of 1.0 specifies use best quality, a value of 0.0 specifies use maximum compression.
* keyword_template (list of str): list of template strings that will be rendered as used as keywords
* live_photo (bool, default=False): if True, will also export the associated .mov for live photos
* location (bool): if True, include location in exported metadata
* merge_exif_keywords (bool): if True, merged keywords found in file's exif data (requires exiftool)
* merge_exif_persons (bool): if True, merged persons found in file's exif data (requires exiftool)
* overwrite (bool, default=False): if True will overwrite files if they already exist
* persons (bool): if True, include persons in exported metadata
* preview_suffix (str): optional string to append to end of filename for preview images
* preview (bool): if True, also exports preview image
* raw_photo (bool, default=False): if True, will also export the associated RAW photo
* render_options (RenderOptions): optional osxphotos.phototemplate.RenderOptions instance to specify options for rendering templates
* replace_keywords (bool): if True, keyword_template replaces any keywords, otherwise it's additive
* sidecar_drop_ext (bool, default=False): if True, drops the photo's extension from sidecar filename (e.g. 'IMG_1234.json' instead of 'IMG_1234.JPG.json')
* sidecar: bit field (int): set to one or more of SIDECAR_XMP, SIDECAR_JSON, SIDECAR_EXIFTOOL

  * SIDECAR_JSON: if set will write a json sidecar with data in format readable by exiftool sidecar filename will be dest/filename.json; includes exiftool tag group names (e.g. ``exiftool -G -j``\ )
  * SIDECAR_EXIFTOOL: if set will write a json sidecar with data in format readable by exiftool sidecar filename will be dest/filename.json; does not include exiftool tag group names (e.g. ``exiftool -j``\ )
  * SIDECAR_XMP: if set will write an XMP sidecar with IPTC data sidecar filename will be dest/filename.xmp

* strip (bool): if True, strip whitespace from rendered templates
* timeout (int, default=120): timeout in seconds used with use_photos_export
* touch_file (bool, default=False): if True, sets file's modification time upon photo date
* update (bool, default=False): if True export will run in update mode, that is, it will not export the photo if the current version already exists in the destination
* use_albums_as_keywords (bool, default = False): if True, will include album names in keywords when exporting metadata with exiftool or sidecar
* use_persons_as_keywords (bool, default = False): if True, will include person names in keywords when exporting metadata with exiftool or sidecar
* use_photos_export (bool, default=False): if True will attempt to export photo via applescript interaction with Photos even if not missing (see also use_photokit, download_missing)
* use_photokit (bool, default=False): if True, will use photokit to export photos when use_photos_export is True
* verbose (Callable): optional callable function to use for printing verbose text during processing; if None (default), does not print output.
* tmpfile (str): optional path to use for temporary files

:raw-html-m2r:`<a name="ExportResults">ExportResults</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``PhotoExporter().export()`` returns an instance of this class.

``ExportResults`` has the following properties:


* datetime: date/time of export in ISO 8601 format
* exported: list of all exported files (A single call to export could export more than one file, e.g. original file, preview, live video, raw, etc.)
* new: list of new files exported when used with update=True
* updated: list of updated files when used with update=True
* skipped: list of skipped files when used with update=True
* exif_updated: list of updated files when used with update=True and exiftool
* touched: list of files touched during export (e.g. file date/time updated with touch_file=True)
* to_touch: Reserved for internal use of export
* converted_to_jpeg: list of files converted to jpeg when convert_to_jpeg=True
* metadata_changed: list of filenames that had metadata changes since last export
* sidecar_json_written: list of JSON sidecars written
* sidecar_json_skipped: list of JSON sidecars skipped when update=True
* sidecar_exiftool_written: list of exiftool sidecars written
* sidecar_exiftool_skipped: list of exiftool sidecars skipped when update=True
* sidecar_xmp_written: list of XMP sidecars written
* sidecar_xmp_skipped: list of XMP sidecars skipped when update=True
* missing: list of missing files
* error: list of tuples containing (filename, error) if error generated during export
* exiftool_warning: list of warnings generated by exiftool during export
* exiftool_error: list of errors generated by exiftool during export
* xattr_written: list of files with extended attributes written during export
* xattr_skipped: list of files where extended attributes were skipped when update=True
* deleted_files: reserved for use by osxphotos CLI
* deleted_directories: reserved for use by osxphotos CLI
* exported_album: reserved for use by osxphotos CLI
* skipped_album: reserved for use by osxphotos CLI
* missing_album: reserved for use by osxphotos CLI

:raw-html-m2r:`<a name="exifwriter">ExifWriter</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``osxphotos.exifwriter.ExifWriter`` provides a way to write EXIF metadata (using `exiftool <https://exiftool.org/>`__\ ) to files. It is used by ``PhotoExporter`` to write metadata to exported files.  It can also be used independently of ``PhotoExporter`` to write metadata to files.  ``ExifWriter`` uses an ``ExifOptions`` options class to configure the output metadata. For example, ``ExifOptions.description_template`` allows you to specify a template to use for writing the ``XMP:Description`` field.

``ExifWriter`` usage:

.. code-block:: python

   from osxphotos.exifwriter import ExifOptions, ExifWriter

   # photo is a PhotoInfo object
   writer = ExifWriter(photo)
   options = ExifOptions(merge_exif_keywords=True)
   # filepath is the path to the file you want to write the metadata to
   writer.write_exif_data(filepath, options)

You can also retrieve the dictionary that will be used to write the metadata without actually writing to file using ``ExifWriter().exiftool_dict()``.

``ExifOptions`` has the following properties:


* description_template (str): Optional template string that will be rendered for use as photo description
* exiftool_flags (list of str): Optional list of flags to pass to exiftool when using exiftool option, e.g ["-m", "-F"]
* exiftool: (bool, default = False): if True, will use exiftool to write metadata to export file
* face_regions: (bool, default=True): if True, will export face regions
* ignore_date_modified (bool): for use with sidecar and exiftool; if True, sets EXIF:ModifyDate to EXIF:DateTimeOriginal even if date_modified is set
* keyword_template (list of str): list of template strings that will be rendered as used as keywords
* location (bool): if True, include location in exported metadata
* merge_exif_keywords (bool): if True, merged keywords found in file's exif data (requires exiftool)
* merge_exif_persons (bool): if True, merged persons found in file's exif data (requires exiftool)
* persons (bool): if True, include persons in exported metadata
* rating (bool, default=True): if True, include the photo's star rating (XMP:Rating) in exported metadata; unrated photos are not written unless favorite_rating is True
* render_options (RenderOptions): Optional osxphotos.phototemplate.RenderOptions instance to specify options for rendering templates
* replace_keywords (bool): if True, keyword_template replaces any keywords, otherwise it's additive
* strip (bool): if True, strip whitespace from rendered templates
* use_albums_as_keywords (bool, default = False): if True, will include album names in keywords when exporting metadata with exiftool or sidecar
* use_persons_as_keywords (bool, default = False): if True, will include person names in keywords when exporting metadata with exiftool or sidecar
* favorite_rating (bool): if True, set XMP:Rating=5 for favorite images; non-favorites get their star rating (XMP:Rating=0 if unrated)

:raw-html-m2r:`<a name="sidecarwriter">SidecarWriter</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``osxphotos.sidecars.SidecarWriter`` is a utility class used by `PhotoExporter <#photoexporter>`__ to write the sidecars (XMP, JSON, exiftool) for exported images. You can use this yourself to write sidecars if needed.

.. code-block:: python

   from osxphotos.sidecars import SidecarWriter

   # photo is a PhotoInfo object
   writer = SidecarWriter(photo)

   # dest is destination folder for sidecar files, options is an ExportOptions, export_results is an ExportResults
   # returns ExportResults of sidecars written or skipped
   results = writer.write_sidecar_files(dest, options, export_results)

You can get the string for the XMP sidecar with ``xmp_sidecar()``\ :

.. code-block:: python

   def xmp_sidecar(
       photo: PhotoInfo,
       options: ExportOptions | None = None,
       extension: str | None = None,
   ) -> str:
       """Returns string for XMP sidecar

       Args:
           photo (PhotoInfo): photo to generate sidecars
           options (ExportOptions): options for export
           extension (Optional[str]): which extension to use for SidecarForExtension property

       Returns:
           str: string containing XMP sidecar
       """

.. code-block:: python

   from osxphotos.sidecars import xmp_sidecar

   sidecar = xmp_sidecar(photo, options, extension)

See implementation for more information.

The JSON string for the exiftool sidecar can be retrieved using the function ``exiftool_json_sidecar`` which has the following signature:

.. code-block:: python

   def exiftool_json_sidecar(
       photo: PhotoInfo,
       options: ExportOptions | ExifOptions | None = None,
       tag_groups: bool = True,
       filename: str | None = None,
   ) -> str:

.. code-block:: python

   from osxphotos.sidecars import exiftool_json_sidecar

   sidecar = exiftool_json_sidecar(photo, options, tag_groups, filename)

See source code for full details.

:raw-html-m2r:`<a name="photosalbum">PhotosAlbum</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``osxphotos.photosalbum.PhotosAlbum`` is a class that represents a Photos album. It is useful for creating albums and adding ``PhotoInfo`` assets to albums in Photos. It uses `PhotoScript <https://github.com/RhetTbull/PhotoScript>`__\ , a Python wrapper around AppleScript, to interact with Photos. An album is created or retrieved using ``__init__()``\ : ``album = PhotosAlbum(name)`` will create the album if it doesn't exist or retrieve it if it does. You can add photos to the album using ``append()`` and ``extend()`` as in Python lists or ``add()`` and ``update()`` as in Python sets (\ ``append()`` and ``add()`` call the same function as do ``extend()`` and ``update()``\ ). Albums behave as sets as adding a asset that is already in the album has no effect. Assets cannot be removed from an album using this class due to limitations in the Photos AppleScript interface.

.. code-block:: python

   """Example that shows how to add PhotoInfo objects to an album in Photos"""

   from osxphotos import PhotosDB
   from osxphotos.photosalbum import PhotosAlbum

   # If album exists it will be used, otherwise it will be created
   album = PhotosAlbum("Best Photos")
   best_photos = [p for p in PhotosDB(verbose=print).photos() if p.score.overall > 0.9]

   # use album.add() or album.append() to add a single photo
   # use album.update() or album.extend() to add an iterable of photos
   album.extend(best_photos)
   print(f"Added {len(best_photos)} photos to album {album.name}")
   print(f"Album contains {len(album.photos())} photos")

:raw-html-m2r:`<a name="textdetection">Text Detection</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The `PhotoInfo.detected_text() <#photoinfo-detected_text>`__ and the ``{detected_text}`` template will perform text detection on the photos in your library. Text detection is a slow process so to avoid unnecessary re-processing of photos, osxphotos will cache the results of the text detection process as an extended attribute on the photo image file.  Extended attributes do not modify the actual file.  The extended attribute is named ``osxphotos.metadata:detected_text`` and can be viewed using the built-in `xattr <https://ss64.com/osx/xattr.html>`__ command or my `osxmetadata <https://github.com/RhetTbull/osxmetadata>`__ tool.  If you want to remove the cached attribute, you can do so with ``xattr`` as follows:

``find ~/Pictures/Photos\ Library.photoslibrary | xargs -I{} xattr -c osxphotos.metadata:detected_text '{}'``

:raw-html-m2r:`<a name="comparelibraries">Compare Libraries</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: python

   from osxphotos.compare_libraries import compare_photos_libraries, PhotosDBDiff

:raw-html-m2r:`<a name="compare-photos-libraries">compare_photos_libraries()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   def compare_photos_libraries(
       library_a: PhotosDB,
       library_b: PhotosDB,
       verbose: Callable[[Any], bool] | None = None,
       signature_function: Callable[[PhotoInfo], Any] | None = None,
       diff_function: Callable[[PhotoInfo, PhotoInfo], Any] | None = None,
   ) -> PhotosDBDiff:
       """Compare two Photos libraries and return a PhotosDBDiff object

       Args:
           library_a: PhotosDB object for first library
           library_b: PhotosDB object for second library
           verbose: function to print verbose output, defaults to None
           signature_function: function to compute signature for a PhotoInfo object, defaults to None
           diff_function: function to compare two PhotoInfo objects, defaults to None

       Returns: PhotosDBDiff object

       Note: signature_function should take a PhotoInfo object as input and return a unique
           signature for the photo; if signature_function is None, the default signature
           function will be used which computes a signature based on the photo's fingerprint
           diff_function should take two PhotoInfo objects as input and return a truthy value
           if the objects are different or a falsy value if they are the same; if diff_function
           is None, the default diff function will be used which compares the dictionary
           representation of the PhotoInfo objects.
       """

:raw-html-m2r:`<a name="PhotosDBDiff">PhotosDBDiff</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   @dataclasses.dataclass
   class PhotosDBDiff:
       """Class to hold differences between two PhotosDB objects"""

       library_a: PhotosDB
       library_b: PhotosDB
       in_a_not_b: list[PhotoInfo]
       in_b_not_a: list[PhotoInfo]
       in_both_same: list[tuple[PhotoInfo, PhotoInfo]]
       in_both_different: list[tuple[PhotoInfo, PhotoInfo, Any]]
       signature: Callable[[PhotoInfo], Any] = photo_signature

This class also the following methods:


* ``asdict()``\ : return dict representation of the diff
* ``json(self, indent=2)``\ : return JSON representation of the diff
* ``csv(self, delimiter=",") -> str``\ : return CSV representation of the diff

``bool(PhotosDBDiff())`` returns True if there are any differences between the libraries.

:raw-html-m2r:`<a name="utility-functions">Utility Functions</a>`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The following functions are located in osxphotos.utils

:raw-html-m2r:`<a name="get-system-library-path">get_system_library_path()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

**MacOS 10.15 Only** Returns path to System Photo Library as string.  On MacOS version < 10.15, returns None.

:raw-html-m2r:`<a name="get-last-library-path">get_last_library_path()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns path to last opened Photo Library as string.

:raw-html-m2r:`<a name="list-photo-libraries">list_photo_libraries()</a>`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Returns list of Photos libraries found on the system.  **Note**\ : On MacOS 10.15, this appears to list all libraries. On older systems, it may not find some libraries if they are not located in ~/Pictures.  Provided for convenience but do not rely on this to find all libraries on the system.

:raw-html-m2r:`<a name="additional-examples">Additional Examples</a>`
-------------------------------------------------------------------------

.. code-block:: python

   import osxphotos


   def main():

       photosdb = osxphotos.PhotosDB("/Users/smith/Pictures/Photos Library.photoslibrary")
       print(f"db file = {photosdb.db_path}")
       print(f"db version = {photosdb.db_version}")

       print(photosdb.keywords)
       print(photosdb.persons)
       print(photosdb.albums)

       print(photosdb.keywords_as_dict)
       print(photosdb.persons_as_dict)
       print(photosdb.albums_as_dict)

       # find all photos with Keyword = Kids and containing person Katie
       photos = photosdb.photos(keywords=["Kids"], persons=["Katie"])
       print(f"found {len(photos)} photos")

       # find all photos that include Katie but do not contain the keyword wedding
       photos = [
           p
           for p in photosdb.photos(persons=["Katie"])
           if p not in photosdb.photos(keywords=["wedding"])
       ]

       # get all photos in the database
       photos = photosdb.photos()
       for p in photos:
           print(
               p.uuid,
               p.filename,
               p.date,
               p.description,
               p.title,
               p.keywords,
               p.albums,
               p.persons,
               p.path,
               p.ismissing,
               p.hasadjustments,
           )


   if __name__ == "__main__":
       main()

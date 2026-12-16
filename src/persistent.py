''' A class for storing objects in a json file
    and to make them behave like persistent objects.
    Whenever the value property is set the json file is updated.
    When the object is made persistent (by instantiating it as a persistent
    object) the file system is checked to see if there is already a persistent
    version available. If not a new json file is created.

    Usage:
    from persistent import persistent
        
    MyPreset = persistent('MyPreset')   # The parameter should be the same as
                                        # the namespace.
                                        # This will become the json filename.
                                        # eg: MyPreset.json
    
    MyPreset.value = {'test': 'hello'}  # value must be JSON serializable
    ## See - https://docs.python.org/3.3/library/json.html#py-to-json-table
    
    print(MyPreset.value)               # Prints out the actual value of the
                                        # persistent object
    print(MyPreset.name)                # Prints out the name of the object
    print(MyPreset.filename)            # Prints out the name used for the
                                        # filename eg: /persistent/MyPreset.json
    persistent.Delete('MyPreset')       # Delete the file holding the values
    persistent.DeleteAll()              # Delete all persistent files

    MyPasswords = persistent('MyPasswords', persistance='High')

    *** NOTE ***
    persistence='Low': Write to RFile area - overwritten on a full build & upload
    persistence='High': Write to the admin file area NOT overwritten on full build
                        & upload... Manage files using SFTP, such as Filezilla or
                        using Delete(<name>) and DeleteAll() methods

    by Rupert Powell
    rpowell@extron.com
    November 2016
'''
from extronlib.system import File, RFile

import json

class persistent():
    """Detect a change in the object and save the value to file"""
    def __init__(self, name, persistence='Low'):
        self.name = name
        self.persistence = persistence
        self.filename = '/persistent/{}.json'.format(self.name)

        if self.persistence == 'Low':
            if not RFile.Exists('/persistent/'):
                RFile.MakeDir('/persistent/')
            try:
                with RFile(self.filename) as f:
                    self.__value = json.load(f)
            except:
                print('New persistent object: {}'.format(name))
                self.__value = None
        elif self.persistence == 'High':
            if not File.Exists('/persistent/'):
                File.MakeDir('/persistent/')
            try:
                with File(self.filename) as f:
                    self.__value = json.load(f)
            except Exception as e:
                print('New persistent object: {}'.format(name))
                self.__value = None
            
    
    def __str__(self):
        return '<{}[{}]: {}>'.format(self.name, self.filename, self.value)
    
    def __repr__(self):
        return self.__str__()
    
    @property
    def value(self):
        return self.__value
    
    @value.setter
    def value(self, value):
        if value != self.__value:
            self.__value = value
            if self.persistence == 'Low':
                with RFile(self.filename, 'w') as f:
                    json.dump(self.__value, f)
            elif self.persistence == 'High':
                with File(self.filename, 'w') as f:
                    json.dump(self.__value, f)

    
    @classmethod
    def Delete(cls, obj):
        """ Delete the specified file used for persistent object
        """
        filename = obj.filename
        try:
            if obj.persistence == 'Low':
                RFile.DeleteFile(filename)
            elif obj.persistence == 'High':
                File.DeleteFile(filename)
        except Exception as e:
            print('In module {}.py {}'.format(cls.__name__, e))
        else:
            print('File {} was deleted'.format(filename))
            
    @classmethod
    def DeleteAll(cls):
        """ Delete ALL files used for persistent objects
        """
        if RFile.Exists('/persistent/'):
            path = '/persistent/'
            files = RFile.ListDir(path)
            for file in files:
                RFile.DeleteFile('{}{}'.format(path, file))
            print('All files were deleted in {}'.format(path))
        if File.Exists('/persistent/'):
            path = '/persistent/'
            files = File.ListDir(path)
            for file in files:
                File.DeleteFile('{}{}'.format(path, file))
            print('All files were deleted in {}'.format(path))


                                

                                                                                                          



from __future__ import annotations



from ansible.module_utils.common.text.converters import to_native





def get_best_parsable_locale(module, preferences=None, raise_on_locale=False):

    



    found = 'C'                                             

    try:

        locale = module.get_bin_path("locale")

        if not locale:

                                                              

            raise RuntimeWarning("Could not find 'locale' tool")



        available = []



        if preferences is None:

                                                                                      

                                                                     

            preferences = ['C.utf8', 'C.UTF-8', 'en_US.utf8', 'en_US.UTF-8', 'C', 'POSIX']



        rc, out, err = module.run_command([locale, '-a'])



        if rc == 0:

            if out:

                available = out.strip().splitlines()

            else:

                raise RuntimeWarning("No output from locale, rc=%s: %s" % (rc, to_native(err)))

        else:

            raise RuntimeWarning("Unable to get locale information, rc=%s: %s" % (rc, to_native(err)))



        if available:

            for pref in preferences:

                if pref in available:

                    found = pref

                    break



    except RuntimeWarning as e:

        if raise_on_locale:

            raise

        else:

            module.debug('Failed to get locale information: %s' % to_native(e))



    module.debug('Matched preferred locale to: %s' % found)



    return found


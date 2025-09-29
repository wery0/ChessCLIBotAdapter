logfile = open("logs.txt", 'w')


def write(from_file, message):
    logfile.write(from_file + ': ' + str(message))
    logfile.flush()

# write('de', 'lul')
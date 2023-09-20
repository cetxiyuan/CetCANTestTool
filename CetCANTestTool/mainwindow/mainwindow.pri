INCLUDEPATH += \
    $$PWD/productwizard
    
include ($$PWD/productwizard/productwizard.pri)

HEADERS += \
        $$PWD/mainwindow.h \
        $$PWD/cetlogmanagerinterface.h \
        $$PWD/cetlicenseinterface.h \
        $$PWD/cetupdateinterface.h \
        $$PWD/cetprogressinterface.h

SOURCES += \
	$$PWD/mainwindow.cpp

FORMS += \
	$$PWD/mainwindow.ui


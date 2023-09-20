#include "productwizard.h"
#include "ui_productwizard.h"

#include <QApplication>
#include <QDesktopWidget>
#include <QMessageBox>

#include <QDebug>

#define MODULE_DESC         "产品向导配置"
#define FULLFUNC_PASSWORD   "zjy49170228"

QGridLayout *ProductWizard::m_layout = nullptr;
QList<struct ProductWizard::ItemMember> ProductWizard::m_items;

ProductWizard::ProductWizard(QLayout *layout, QWidget *parent) :
    QDialog(parent),
    ui(new Ui::ProductWizard)
    , m_settings(new QSettings("Configs/ProductWizard.ini", QSettings::IniFormat))
{
    ui->setupUi(this);
    setWindowTitle(tr(MODULE_DESC));

    ui->customWizardGroupBox->setLayout(layout);
    ui->stackedWidget->setCurrentIndex(0);
    ui->basicsRadioButton->setChecked(true);

    // 让控件在屏幕中居中显示
    QRect screenRect = QApplication::desktop()->screenGeometry();
    QSize componentSize = this->sizeHint();
    int x = (screenRect.width() - componentSize.width()) / 2;
    int y = (screenRect.height() - componentSize.height()) / 2;
    this->move(x, y);
}

ProductWizard::~ProductWizard()
{
    delete ui;
}

void ProductWizard::addItem(bool displayable, const QString &text, 
        QAction *act1, QAction *act2, QAction *act3)
{
    struct ItemMember item;

    item.isActions = true;
    if (act1) item.objects << act1;
    if (act2) item.objects << act2;
    if (act3) item.objects << act3;
    addItem_helper(displayable, text, item);
}

void ProductWizard::addItem(bool displayable, const QString &text, 
        QWidget *wgt1, QWidget *wgt2, QWidget *wgt3)
{
    struct ItemMember item;

    item.isWidgets = true;
    if (wgt1) item.objects << wgt1;
    if (wgt2) item.objects << wgt2;
    if (wgt3) item.objects << wgt3;
    addItem_helper(displayable, text, item);
}

void ProductWizard::addItems(bool displayable, const QString &text, QList<QAction *> &actions)
{
    struct ItemMember item;

    item.isActions = true;
    foreach (QAction *action, actions) {
        item.objects << action;
    }
    addItem_helper(displayable, text, item);
}

void ProductWizard::addItems(bool displayable, const QString &text, QList<QWidget *> &widgets)
{
    struct ItemMember item;

    item.isWidgets = true;
    foreach (QWidget *widget, widgets) {
        item.objects << widget;
    }
    addItem_helper(displayable, text, item);
}

QGridLayout *ProductWizard::wizardLayout()
{
    return m_layout;
}

int ProductWizard::exec()
{
    m_settings->beginGroup(QLatin1String("Configure"));
    int index = 0;
    int type = m_settings->value(QLatin1String("Type"), 0).toInt();
    for (index = 0; index < m_items.size(); ++index) {
        int value = m_settings->value(tr("QCheckBox%1").arg(index), -1).toInt();
        if (-1 == value)
            break;
        struct ItemMember item = m_items.at(index);
        switch (type) {
        case TYPE_BASICS:
            setVisible_helper(false, item);
            break;
        case TYPE_CUSTOM:
            setVisible_helper(value, item);
            break;
        case TYPE_FULLFUNC:
            setVisible_helper(true, item);
            break;
        }
    }
    m_settings->endGroup();
    
    return (index > 0)? Accepted : QDialog::exec();
}

void ProductWizard::addItem_helper(bool displayable, const QString &text, struct ItemMember &item)
{
    static int index;
    static int currentRow = 0;
    static int currentColumn = 0;

    item.checkBox = new QCheckBox(text);
    item.checkBox->setObjectName(tr("QCheckBox%1").arg(index++));
    if (displayable) {
        qDebug() << "addItem_helper" << currentRow << currentColumn << text;
        if (!m_layout)
            m_layout = new QGridLayout();
        m_layout->addWidget(item.checkBox, currentRow, currentColumn++);
        if (currentColumn >= 2) {
            currentColumn = 0;
            currentRow++;
        }
    }
    m_items << item;
}

void ProductWizard::setVisible_helper(bool visible, struct ItemMember &item)
{
    foreach (QObject *object, item.objects) {
        if (item.isActions) {
            QAction *action = static_cast<QAction *>(object);
            action->setVisible(visible);
        } else if (item.isWidgets) {
            QWidget *widget = static_cast<QWidget *>(object);
            widget->setVisible(visible);
        }
    }
}

void ProductWizard::on_okButton_clicked()
{
    Type type = TYPE_BASICS;
    if (ui->basicsRadioButton->isChecked()) {
        type = TYPE_BASICS;
    } else if (ui->customRadioButton->isChecked()) {
        type = TYPE_CUSTOM;
    } else if (ui->fullFuncRadioButton->isChecked()) {
        type = TYPE_FULLFUNC;
        QString password = ui->fullFuncPasswordLineEdit->text();
        if (password.compare(FULLFUNC_PASSWORD)) {
            QMessageBox::warning(this, tr("警告"), tr("启用密码错误\t"));
            return;
        }
    }

    m_settings->beginGroup(QLatin1String("Configure"));
    m_settings->setValue(QLatin1String("Type"), type);
    for (int index = 0; index < m_items.size(); ++index) {
        struct ItemMember item = m_items.at(index);
        switch (type) {
        case TYPE_BASICS:
            setVisible_helper(false, item);
            break;
        case TYPE_CUSTOM:
            setVisible_helper(item.checkBox->isChecked(), item);
            break;
        case TYPE_FULLFUNC:
            setVisible_helper(true, item);
            break;
        }
        m_settings->setValue(item.checkBox->objectName(), (int)item.checkBox->isChecked());
    }
    m_settings->endGroup();
    
    done(Accepted);
}

void ProductWizard::on_basicsRadioButton_clicked()
{
    ui->stackedWidget->setCurrentIndex(0);
}

void ProductWizard::on_customRadioButton_clicked()
{
    ui->stackedWidget->setCurrentIndex(1);
}

void ProductWizard::on_fullFuncRadioButton_clicked()
{
    ui->stackedWidget->setCurrentIndex(2);
}

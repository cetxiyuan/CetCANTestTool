#ifndef PRODUCTWIZARD_H
#define PRODUCTWIZARD_H

#include <QDialog>
#include <QGridLayout>
#include <QCheckBox>
#include <QSettings>

namespace Ui {
class ProductWizard;
}

class ProductWizard : public QDialog
{
    Q_OBJECT

public:
    explicit ProductWizard(QLayout *layout, QWidget *parent = nullptr);
    ~ProductWizard();
    static void addItem(bool displayable, const QString &text, 
        QAction *act1, QAction *act2 = nullptr, QAction *act3 = nullptr);
    static void addItem(bool displayable, const QString &text, 
        QWidget *wgt1, QWidget *wgt2 = nullptr, QWidget *wgt3 = nullptr);
    static void addItems(bool displayable, const QString &text, QList<QAction *> &actions);
    static void addItems(bool displayable, const QString &text, QList<QWidget *> &widgets);
    static QGridLayout *wizardLayout();
    int exec();

private:
    enum Type {
        TYPE_BASICS = 0,     /**< 基础版 */
        TYPE_CUSTOM,         /**< 定制版 */
        TYPE_FULLFUNC,       /**< 全功能版 */
    };
    struct ItemMember {
        ItemMember() : checkBox(nullptr), objects(), isActions(0), isWidgets(0)    { }
        QCheckBox *checkBox;
        QList<QObject *> objects;
        int isActions : 1;
        int isWidgets : 1;
    };
    static void addItem_helper(bool displayable, const QString &text, struct ItemMember &item);
    void setVisible_helper(bool visible, struct ItemMember &item);

private slots:
    void on_okButton_clicked();

    void on_basicsRadioButton_clicked();

    void on_customRadioButton_clicked();

    void on_fullFuncRadioButton_clicked();

private:
    Ui::ProductWizard *ui;
    QSettings *const m_settings;
    static QGridLayout *m_layout;
    static QList<struct ItemMember> m_items;
};

#endif // PRODUCTWIZARD_H
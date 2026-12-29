import unittest
from unittest.mock import Mock

from src.main.resources.setup_utils import GlassfishActions


class TestGlassfishRegisterDB(unittest.TestCase):
    validation_options = {
        "--validateatmostonceperiod=60",
        "--validationtable=dual",
        "--creationretryattempts=10",
        "--isconnectvalidatereq=true",
    }

    def pool_options(self, driver):
        actions = Mock(spec=GlassfishActions)
        GlassfishActions.registerDB(actions, "pool", driver, "jdbc:test", "user", "pass")
        command = actions._asadmin.call_args_list[0].args[0].split()
        self.assertEqual(command[0], "create-jdbc-connection-pool")
        return set(command)

    def test_validation_and_retries_for_oracle_and_mysql(self):
        for driver in ("oracle.jdbc.pool.OracleDataSource",
                       "com.mysql.jdbc.jdbc2.optional.MysqlDataSource",
                       "com.mysql.cj.jdbc.MysqlDataSource"):
            with self.subTest(driver=driver):
                self.assertLessEqual(self.validation_options, self.pool_options(driver))

    def test_other_drivers_keep_default_options(self):
        options = self.pool_options("org.postgresql.ds.PGSimpleDataSource")
        self.assertFalse(self.validation_options & options)

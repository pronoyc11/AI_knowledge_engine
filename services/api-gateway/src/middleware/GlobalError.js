export const GlobalError = (err, req, res, next) => {
    console.log(err);
  return res.status(err.statusCode).json({
    success: false,
    message: err.message,
  });
};
